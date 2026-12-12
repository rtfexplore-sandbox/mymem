# Architecture: current state

How My Memory is built, as it stands today. It covers only what `input-docs/requirements.md` asks for: `mym capture add --text`.

This is the Current State document. Why each choice was made: [architecture-decisions.md](architecture-decisions.md).

## Language and tools

- Python 3.13.18 exactly, managed with uv. The project pins it in uv's `.python-version` file, and `pyproject.toml` allows only Python 3.13, so every build and every machine uses the same version. Moving to another version is an Input Document change.
- ruff for lint and formatting, pytest for tests.

## Packages

The program uses the Python standard library only. It needs no package.

The table below is the approved-packages list: every package named in `pyproject.toml` must be in it.

**Do not change this table's shape: it's read by a script** (`scripts/check_packages.py`). Keep it the only table under this heading, keep its columns, and put one package name in the first column of each row.

| Package | Used for | Kind |
|---|---|---|
| pytest | running the tests | development only, already in `pyproject.toml` |
| ruff | lint and formatting | development only, already in `pyproject.toml` |
| uv_build | building the package (the build backend) | build only, already in `pyproject.toml` |

A coding agent must not add any other package. A new package is added to this table first, by a change to this document. The approved-packages PR check fails any PR whose `pyproject.toml` names a package that is not in this table. It checks only the packages named directly; the packages they pull in are left to GitHub's dependency review check.

The front matter is written as plain text, so no YAML package is needed.

## Layout

```
src/mymem/
  __init__.py    version number, which `mym --version` prints
  __main__.py    lets `python -m mymem` run the command
  cli.py         the mym command: reads the arguments, prints, sets the exit code
  capture.py     makes one capture: checks the text, picks the file name, writes the file
tests/
  test_capture.py   unit tests for capture.py
  test_cli.py       command tests and end-to-end tests
```

- `cli.py` uses `argparse` with a sub-command for each noun (`capture`) and verb (`add`), so later commands fit the same pattern.
- `capture.py` knows nothing about the command line. It takes the text, the capture folder and the current time, and returns the path of the file it wrote, or raises an error that `cli.py` turns into a message and exit code 1.
- The current time is passed in rather than read inside `capture.py`, so tests can use a fixed time.
- `mym --version` prints `mymem.__version__`, using `argparse`'s built-in version action. The same number is also written in `pyproject.toml`, and a test checks the two are the same, so they can't drift apart.
- The file is created with exclusive mode (`open(path, "x")`), so an existing file is never overwritten, even if two captures race for the same name.
- If the file was created but writing it then fails (for example, the disk is full), the partly written file is deleted before the error is raised, so a failed capture leaves no file.

## The command

`pyproject.toml` declares the command, so installing My Memory puts `mym` on the path:

```toml
[project.scripts]
mym = "mymem.cli:main"
```

## Settings

The only setting is the capture folder, read from the environment variable `MYM_CAPTURE_DIR`, with the default `~/mymem/captures`. There is no settings file yet.

## Times

The capture time is the computer's local time, with its offset from UTC, to the second. A GitHub Codespace runs on UTC unless it is set otherwise, so captures made there show `+00:00`.

## Security

- No network, no shell commands, and no reading of files other than the capture folder.
- The text is written as data and never run or interpreted.
