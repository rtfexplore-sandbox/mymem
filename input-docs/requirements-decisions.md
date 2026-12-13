# Requirements: decision record

The history of why the Requirements are what they are. Entries are added, never edited, newest at the bottom. What is true now is in [requirements.md](requirements.md); when the two differ, the Current State document wins.

These documents were carried over on 2026-12-10 from the prototype repository, rtfexplore-sandbox/mybrain, with the product renamed. PR and issue numbers in entries before that date refer to that repository.

## 2026-12-07: First requirements for `mym capture add --text`

Decided by Rob.

- **Scope.** Only `mym capture add --text` and help. `--file`, `--url`, the clipboard and the database come later. Why: keeps the first milestone small.
- **Command style.** Noun then verb, such as `mym capture add` (decided 2026-12-05). Why: many commands are coming, and grouping keeps them findable.
- **Capture folder.** Read from the environment variable `MYM_CAPTURE_DIR`, default `~/mymem/captures`. Why: the simplest setting; tests can point it at a temporary folder. A `--folder` option and a settings file were the alternatives.
- **File name.** `YYYY-MM-DD-HHMMSS.md` from the capture time, with `-2`, `-3` for a second capture in the same second; an existing file is never overwritten. Why: names sort by time and never collide.
- **Date in the front matter.** `captured:` with local date and time to the second and the offset from UTC. Why: several captures a day stay in order, and the time is unambiguous. Date only was the alternative.
- **File layout.** Front matter, one blank line, then the text exactly as typed, in UTF-8, ending with one newline. Why: the user's text is never changed.
- **Empty text.** Refused with a message, no file, exit code 1.
- **Missing capture folder.** An error; the folder is not created. Why: a typo in the setting shouldn't quietly create a new folder.
- **Output.** Success prints the new file's full path. Errors print a plain message to standard error and exit with code 1. Wrong usage (a missing `--text`, an unknown command or option) prints the usage and what is wrong, and exits with code 2.
- **Security.** A short section in this document rather than a separate one (recommendation, not yet a project-wide decision).

## 2026-12-08: Category Theory example text

Decided by Rob.

- **Example text.** The scenario examples use definitions of terms and concepts from category theory, such as "Functor: a map between categories that preserves composition", instead of everyday notes. CAP-1 and CAP-2 were changed to match; their behaviour is unchanged. CAP-2 now shows symbols (`η`, `⇒`) and a line break instead of an accent. Why: one consistent, clearly made-up source of examples.

## 2026-12-08: Line breaks at the end, `~` and relative capture folders

Decided by Rob. The first build (PR 13, PR Order #11) found three places where the requirements were silent or pulled two ways.

- **Text that ends with a line break.** The text is kept exactly, and one newline is always added after it, so text that already ends with a line break gives a file that ends with two. Written into CAP-2. Why: the user's text is never changed (CAP-2) and every file ends with a newline (CAP-1). Adding the newline only when the text lacks one was the alternative.
- **Relative capture folder.** `mym` always prints the file's full path, even when `MYM_CAPTURE_DIR` is relative. Why: CAP-1 promises the full path, and a full path can be pasted anywhere. Refusing a relative folder was the alternative.
- **`~` in `MYM_CAPTURE_DIR`.** A leading `~` means the user's home folder. Why: the default is written `~/mymem/captures`, and a `~` typed inside quotes reaches `mym` unexpanded. Leaving it as a folder literally named `~` was the alternative.

## 2026-12-08: Error messages for capture folders and failed writes

Decided by Rob. The hands-off build of PR Order #12 (PR 16) made these choices where the requirements left the detail open; they are now written in so later commands follow them.

- **The system's reason in CAP-6.** The message ends with the operating system's short reason, such as `Permission denied`, not Python's longer `[Errno 13] Permission denied: '...'` text. Why: plain words for the user, and the folder is already named earlier in the message. Python's full text was the alternative.
- **Full folder path in error messages.** CAP-5 and CAP-6 name the capture folder by its full path, even when `MYM_CAPTURE_DIR` is relative or starts with `~`. Why: it matches the rule that `mym` always prints full paths. Showing the folder as typed was the alternative.

## 2026-12-09: `mym --version`

Decided by Rob.

- **A version option.** `mym --version` prints `mym 0.1.0` to standard output and exits with code 0 (CAP-9). Why: it tells the user which merged version of `mym` is installed, which matters once it is installed from main on a Mac. `mym version`, a noun-then-verb command, was the alternative; `--version` is the usual form for command-line tools and is built into `argparse`.

## 2026-12-10: The product's name is My Memory

Decided by Rob.

- **Name.** The product is My Memory. The command is `mym`, the repository and the Python package are `mymem`, the setting is `MYM_CAPTURE_DIR` and the default capture folder is `~/mymem/captures`. Why: "MyBrain" was a placeholder. Building the new repository under the real name from the start avoids a rename later. Renaming the prototype as a factory test was the alternative.

## 2026-12-12: Edge cases found while building

Decided by Rob, from the findings of the builds of PR Order #3 (issue #15) and PR Order #4 (issue #17). Each accepts the choice the build made.

- **A bare `mym` is a usage error (CAP-8).** It prints usage to standard error and exits with code 2. Why: a command is required, the same as a missing `--text`.
- **Empty text is checked before the folder (CAP-4).** When both are wrong, the empty-text error is reported. Why: the text is the person's own input, so it is the first thing to fix.
- **A capture folder path that is a file is reported as "does not exist" (CAP-5).** Why: no new message, and the person's fix is the same. A separate "is not a folder" message was the alternative, which would need a rework PR Order.
- **Every write failure uses the CAP-6 message (CAP-6).** A full disk or any other system error gives `could not write the capture in <folder>: <reason>`, and a partly written file is deleted. Why: one format for every write failure, and CAP-6 already says no file is left.
