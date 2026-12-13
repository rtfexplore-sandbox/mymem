# Architecture: decision record

The history of why My Memory is built the way it is. Entries are added, never edited, newest at the bottom. What is true now is in [architecture.md](architecture.md); when the two differ, the Current State document wins.

These documents were carried over on 2026-12-10 from the prototype repository, rtfexplore-sandbox/mybrain, with the product renamed. PR and issue numbers in entries before that date refer to that repository.

## 2026-12-07: First architecture for `mym capture add --text`

Decided by Rob.

- **Language.** Python 3.13 with uv, ruff and pytest (Python decided 2026-12-04). Why: the repository template already uses them.
- **No packages.** The standard library only; the front matter is written as plain text, with no YAML package. Why: nothing in the first command needs one, and every package is planned here, never added by a coding agent.
- **Two modules.** `cli.py` handles the command line; `capture.py` makes the capture and knows nothing about the command line. Why: the capture logic can be tested on its own, and later commands reuse the same pattern.
- **The time is passed in.** `capture.py` receives the current time instead of reading the clock. Why: tests can use a fixed time.
- **Exclusive file creation.** Files are opened with `open(path, "x")`. Why: an existing file can never be overwritten.
- **Setting from an environment variable.** No settings file yet. Why: the smallest setting that works.
- **Separate decision records.** Each Input Document has a Current State document and a separate decision record file (decided 2026-12-02; Rob confirmed separate files 2026-12-07). Why: the decision records will grow fast, and keeping them apart stops an agent from mistaking an old decision for the current state.

## 2026-12-07: Approved-packages check

Decided by Rob.

- **The Packages table is the approved list.** It stays inside `architecture.md` rather than in a separate file, with a note not to change its shape because a script reads it. Why: keep things in a small number of places.
- **A PR check enforces it.** `scripts/check_packages.py` runs on every PR and fails if `pyproject.toml` names a package that is not in the table. Why: the rule "a coding agent must not add a package" becomes a machine check instead of a rule that can be forgotten.
- **Direct packages only.** The packages that the approved ones pull in are not listed; GitHub's dependency review check covers them. Why: listing every package pulled in would make the table long and change with each update.
- **`uv_build` added to the table.** It was already in `pyproject.toml` as the build backend, so the list now matches what is declared.

## 2026-12-08: A failed write leaves no file

Decided by Rob. The hands-off build of PR Order #12 (PR 16) made this choice; it is now written in so later commands that write files follow it.

- **Partly written files are deleted.** If a capture file was created but writing it then failed (for example, a full disk), the file is deleted before the error is raised. Why: CAP-6 says a failed capture writes no file. Leaving the partial file was the alternative.

## 2026-12-12: Python version pinned exactly

Decided by Rob, from the findings of the build of PR Order #2 (issue #10).

- **Python 3.13.18, pinned.** The project uses exactly this version, through uv's `.python-version` file, and `pyproject.toml` allows only 3.13. Why: tool versions are planned up front and not left to the builder, and a build should not shift because a newer Python came out. The build of #2 had allowed 3.13 or newer, and the build machine used 3.14.4. "3.13 or newer" was the alternative: less to maintain, but builds can change under you.
