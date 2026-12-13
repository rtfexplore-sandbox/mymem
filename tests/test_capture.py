import errno
import os
from datetime import datetime, timedelta, timezone

import pytest

from mymem.capture import CaptureError, capture_text

PST = timezone(timedelta(hours=-8))
NOW = datetime(2026, 12, 7, 15, 42, 10, tzinfo=PST)


def test_cap_1_writes_capture_file(tmp_path):
    text = "Functor: a map between categories that preserves composition"
    path = capture_text(text, tmp_path, NOW)
    assert path == tmp_path / "2026-12-07-154210.md"
    assert path.read_text(encoding="utf-8") == (
        "---\n"
        "captured: 2026-12-07T15:42:10-08:00\n"
        "---\n"
        "\n"
        "Functor: a map between categories that preserves composition\n"
    )


def test_cap_2_keeps_text_exactly_as_typed(tmp_path):
    text = "Natural transformation η: F ⇒ G\none morphism η_X for each object X"
    path = capture_text(text, tmp_path, NOW)
    body = path.read_bytes().decode("utf-8").split("---\n\n", 1)[1]
    assert body == text + "\n"


def test_cap_2_text_ending_in_line_break_gets_one_more_newline(tmp_path):
    text = "Morphism: an arrow from one object to another\n"
    path = capture_text(text, tmp_path, NOW)
    assert path.read_text(encoding="utf-8").endswith(text + "\n")
    assert path.read_text(encoding="utf-8").endswith("another\n\n")


def test_cap_2_text_is_not_trimmed(tmp_path):
    text = "  Object: a thing in a category  "
    path = capture_text(text, tmp_path, NOW)
    assert path.read_text(encoding="utf-8").endswith("\n\n" + text + "\n")


def test_cap_3_same_second_gets_suffix_2(tmp_path):
    first = tmp_path / "2026-12-07-154210.md"
    first.write_text("Morphism: an arrow from one object to another\n")
    path = capture_text("Functor: a map between categories", tmp_path, NOW)
    assert path == tmp_path / "2026-12-07-154210-2.md"
    assert first.read_text() == "Morphism: an arrow from one object to another\n"


def test_cap_3_third_capture_gets_suffix_3(tmp_path):
    capture_text("Object: a thing in a category", tmp_path, NOW)
    capture_text("Morphism: an arrow from one object to another", tmp_path, NOW)
    path = capture_text("Functor: a map between categories", tmp_path, NOW)
    assert path == tmp_path / "2026-12-07-154210-3.md"
    assert len(list(tmp_path.iterdir())) == 3


@pytest.mark.parametrize("text", ["", "   ", "\t", "\n", " \t\n "])
def test_cap_4_empty_text_is_refused(tmp_path, text):
    with pytest.raises(CaptureError) as error:
        capture_text(text, tmp_path, NOW)
    assert str(error.value) == "the text is empty, nothing was captured"
    assert list(tmp_path.iterdir()) == []


def test_cap_5_missing_folder_is_refused_and_not_created(tmp_path):
    missing = tmp_path / "no-such-folder"
    with pytest.raises(CaptureError) as error:
        capture_text("Functor: a map between categories", missing, NOW)
    assert str(error.value) == f"the capture folder does not exist: {missing}"
    assert not missing.exists()


def test_cap_6_unwritable_folder_gives_short_reason(tmp_path, monkeypatch):
    def refuse(*args, **kwargs):
        raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), "x")

    monkeypatch.setattr("builtins.open", refuse)
    with pytest.raises(CaptureError) as error:
        capture_text("Functor: a map between categories", tmp_path, NOW)
    monkeypatch.undo()
    assert str(error.value) == (
        f"could not write the capture in {tmp_path}: Permission denied"
    )
    assert list(tmp_path.iterdir()) == []


def test_cap_6_failed_write_leaves_no_partial_file(tmp_path, monkeypatch):
    real_open = open

    class FailingFile:
        def __init__(self, file):
            self.file = file

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.file.close()

        def write(self, content):
            self.file.write(content[:5])
            self.file.flush()
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))

    monkeypatch.setattr(
        "builtins.open", lambda *a, **k: FailingFile(real_open(*a, **k))
    )
    with pytest.raises(CaptureError) as error:
        capture_text("Functor: a map between categories", tmp_path, NOW)
    monkeypatch.undo()
    assert str(error.value).endswith(": No space left on device")
    assert list(tmp_path.iterdir()) == []
