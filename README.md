# mymem

My Memory is a command-line personal knowledge base. Its command is `mym`.

## What mym does today

`mym capture add --text "..."` saves a short note as a markdown file (a capture) and prints the full path of the new file. `mym --help` shows the usage and `mym --version` prints the version number. Nothing else is built yet.

- Captures are saved in the folder named by the environment variable `MYM_CAPTURE_DIR`. If it is not set, they go in `~/mymem/captures`. The folder must already exist: `mym` does not create it.
- Each capture is named after the local date and time, such as `2026-12-07-154210.md`. An existing file is never overwritten.
- Empty text is refused with an error and nothing is saved.

Details and exact messages: [input-docs/requirements.md](input-docs/requirements.md).

## Install and try it

You need [uv](https://docs.astral.sh/uv/). In a clone of this repository (or a Codespace):

```
scripts/setup
mkdir -p ~/mymem/captures
uv run mym capture add --text "Functor: a map between categories that preserves composition"
```

`mym` prints the path of the new file, for example `/home/vscode/mymem/captures/2026-12-07-154210.md`. Open that file to see the note.

To check the code, run `scripts/test` (tests) and `scripts/lint` (lint and format check).

## How this repository is built

This repository is built by the [Software Factory](https://github.com/rtfexplore-sandbox/software-factory). What My Memory must do, and how, is written in [input-docs/](input-docs/README.md). The work is ordered as PR Orders (GitHub issues labelled `sf:type:pr-order`), and each one is built into exactly one pull request that a person reviews and merges.

The factory version this project uses is pinned in .github/workflows/.
