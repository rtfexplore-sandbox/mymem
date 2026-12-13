import re
import subprocess
import sys
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import mymem
from mymem import cli

PST = timezone(timedelta(hours=-8))
NOW = datetime(2026, 12, 7, 15, 42, 10, tzinfo=PST)
FUNCTOR = "Functor: a map between categories that preserves composition"


@pytest.fixture
def folder(tmp_path, monkeypatch):
    captures = tmp_path / "captures"
    captures.mkdir()
    monkeypatch.setenv("MYM_CAPTURE_DIR", str(captures))
    monkeypatch.setattr(cli, "current_time", lambda: NOW)
    return captures


def test_foundation_version_matches_pyproject():
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    declared = tomllib.loads(pyproject.read_text())["project"]["version"]
    assert mymem.__version__ == declared


def test_cap_1_command_saves_capture_and_prints_path(folder, capsys):
    code = cli.main(["capture", "add", "--text", FUNCTOR])
    out = capsys.readouterr()
    expected = folder / "2026-12-07-154210.md"
    assert code == 0
    assert out.out == f"{expected}\n"
    assert out.err == ""
    assert expected.read_text(encoding="utf-8") == (
        "---\ncaptured: 2026-12-07T15:42:10-08:00\n---\n\n" + FUNCTOR + "\n"
    )


def test_cap_2_command_keeps_symbols_and_line_breaks(folder, capsys):
    text = "Natural transformation η: F ⇒ G\none morphism η_X for each object X"
    assert cli.main(["capture", "add", "--text", text]) == 0
    saved = (folder / "2026-12-07-154210.md").read_bytes().decode("utf-8")
    assert saved.endswith("---\n\n" + text + "\n")


def test_cap_1_default_capture_folder_is_in_home(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    (home / "mymem" / "captures").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("MYM_CAPTURE_DIR", raising=False)
    monkeypatch.setattr(cli, "current_time", lambda: NOW)
    assert cli.main(["capture", "add", "--text", FUNCTOR]) == 0
    expected = home / "mymem" / "captures" / "2026-12-07-154210.md"
    assert capsys.readouterr().out == f"{expected}\n"


def test_cap_1_empty_variable_uses_default_folder(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    (home / "mymem" / "captures").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("MYM_CAPTURE_DIR", "")
    monkeypatch.setattr(cli, "current_time", lambda: NOW)
    assert cli.main(["capture", "add", "--text", FUNCTOR]) == 0
    assert (home / "mymem" / "captures" / "2026-12-07-154210.md").exists()


def test_cap_1_leading_tilde_means_home_folder(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    (home / "notes").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("MYM_CAPTURE_DIR", "~/notes")
    monkeypatch.setattr(cli, "current_time", lambda: NOW)
    assert cli.main(["capture", "add", "--text", FUNCTOR]) == 0
    expected = home / "notes" / "2026-12-07-154210.md"
    assert capsys.readouterr().out == f"{expected}\n"


def test_cap_1_relative_folder_prints_full_path(tmp_path, monkeypatch, capsys):
    (tmp_path / "notes").mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MYM_CAPTURE_DIR", "notes")
    monkeypatch.setattr(cli, "current_time", lambda: NOW)
    assert cli.main(["capture", "add", "--text", FUNCTOR]) == 0
    expected = (tmp_path / "notes" / "2026-12-07-154210.md").resolve()
    assert capsys.readouterr().out == f"{expected}\n"


def test_cap_7_main_help_names_capture(capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(["--help"])
    assert stop.value.code == 0
    assert "capture" in capsys.readouterr().out


def test_cap_7_capture_add_help_names_text_option(capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(["capture", "add", "--help"])
    assert stop.value.code == 0
    assert "--text" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [
        ["capture", "add"],
        ["capture", "remove"],
        ["frobnicate"],
        ["capture", "add", "--text", FUNCTOR, "--bogus"],
        [],
    ],
)
def test_cap_8_wrong_use_prints_usage_and_exits_2(args, folder, capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(args)
    out = capsys.readouterr()
    assert stop.value.code == 2
    assert "usage:" in out.err
    assert out.out == ""
    assert list(folder.iterdir()) == []


def test_cap_1_end_to_end_saves_capture(tmp_path):
    env = {"MYM_CAPTURE_DIR": str(tmp_path), "PATH": str(Path(sys.executable).parent)}
    done = subprocess.run(
        ["mym", "capture", "add", "--text", FUNCTOR],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert done.returncode == 0
    files = list(tmp_path.iterdir())
    assert len(files) == 1
    assert re.fullmatch(r"\d{4}-\d\d-\d\d-\d{6}\.md", files[0].name)
    assert done.stdout == f"{files[0]}\n"
    lines = files[0].read_text(encoding="utf-8").split("\n")
    assert re.fullmatch(
        r"captured: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d", lines[1]
    )
    assert lines[4] == FUNCTOR


def test_cap_3_command_same_second_prints_suffixed_path(folder, capsys):
    cli.main(["capture", "add", "--text", FUNCTOR])
    capsys.readouterr()
    code = cli.main(["capture", "add", "--text", "Morphism: an arrow"])
    assert code == 0
    assert capsys.readouterr().out == f"{folder / '2026-12-07-154210-2.md'}\n"
    assert FUNCTOR in (folder / "2026-12-07-154210.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("text", ["", "   "])
def test_cap_4_command_empty_text_exits_1(text, folder, capsys):
    code = cli.main(["capture", "add", "--text", text])
    out = capsys.readouterr()
    assert code == 1
    assert out.out == ""
    assert out.err == "error: the text is empty, nothing was captured\n"
    assert list(folder.iterdir()) == []


def test_cap_5_command_missing_folder_exits_1(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MYM_CAPTURE_DIR", "no-such-folder")
    code = cli.main(["capture", "add", "--text", FUNCTOR])
    out = capsys.readouterr()
    assert code == 1
    assert out.out == ""
    assert out.err == (
        f"error: the capture folder does not exist: {tmp_path / 'no-such-folder'}\n"
    )
    assert list(tmp_path.iterdir()) == []


def test_cap_6_command_unwritable_folder_exits_1(folder, monkeypatch, capsys):
    def refuse(*args, **kwargs):
        raise PermissionError(13, "Permission denied", "x")

    monkeypatch.setattr("builtins.open", refuse)
    code = cli.main(["capture", "add", "--text", FUNCTOR])
    monkeypatch.undo()
    out = capsys.readouterr()
    assert code == 1
    assert out.out == ""
    assert out.err == (
        f"error: could not write the capture in {folder}: Permission denied\n"
    )
    assert list(folder.iterdir()) == []


def test_cap_9_version_prints_name_and_number(capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(["--version"])
    out = capsys.readouterr()
    assert stop.value.code == 0
    assert out.out == "mym 0.1.0\n"
    assert out.err == ""


def test_cap_9_version_works_without_capture_folder(tmp_path, monkeypatch, capsys):
    missing = tmp_path / "no-such-folder"
    monkeypatch.setenv("MYM_CAPTURE_DIR", str(missing))
    with pytest.raises(SystemExit) as stop:
        cli.main(["--version"])
    out = capsys.readouterr()
    assert stop.value.code == 0
    assert out.out == "mym 0.1.0\n"
    assert out.err == ""
    assert list(tmp_path.iterdir()) == []


def test_cap_9_end_to_end_version(tmp_path):
    env = {
        "MYM_CAPTURE_DIR": str(tmp_path / "no-such-folder"),
        "PATH": str(Path(sys.executable).parent),
    }
    done = subprocess.run(
        ["mym", "--version"],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert done.returncode == 0
    assert done.stdout == "mym 0.1.0\n"
    assert done.stderr == ""
    assert list(tmp_path.iterdir()) == []


def test_cap_4_end_to_end_empty_text_is_refused(tmp_path):
    env = {"MYM_CAPTURE_DIR": str(tmp_path), "PATH": str(Path(sys.executable).parent)}
    done = subprocess.run(
        ["mym", "capture", "add", "--text", "  "],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert done.returncode == 1
    assert done.stdout == ""
    assert done.stderr == "error: the text is empty, nothing was captured\n"
    assert list(tmp_path.iterdir()) == []
