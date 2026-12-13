# Testing: decision record

The history of why My Memory is tested the way it is. Entries are added, never edited, newest at the bottom. What is true now is in [testing.md](testing.md); when the two differ, the Current State document wins.

These documents were carried over on 2026-12-10 from the prototype repository, rtfexplore-sandbox/mybrain, with the product renamed. PR and issue numbers in entries before that date refer to that repository.

## 2026-12-07: First testing approach for `mym capture add --text`

Decided by Rob.

- **Test first.** Every behaviour gets a failing test before its code (the factory's test-driven development decision, 2026-12-02).
- **A test per scenario, named by its ID.** Such as `test_cap_1_...`. Why: anyone can find the tests for a scenario, and a later independent checker can confirm each scenario is covered.
- **Three levels: unit, command, end to end.** Why: unit tests pin down the details, command tests check what the user sees, and end-to-end tests prove the installed `mym` really runs.
- **Temporary folders only.** Every test sets `MYM_CAPTURE_DIR` to a folder under `tmp_path`. Why: no test touches a real capture or the home folder.
- **Made-up data only.** Never a real capture, because the repository is public.
- **Write failure simulated.** CAP-6 makes the write raise `PermissionError`. Why: folder permissions are not enforced for the root user, so a read-only folder isn't a reliable test.

## 2026-12-08: Category Theory example text

Decided by Rob.

- **Test data comes from category theory.** Every example text in tests is a definition of a term or concept from category theory. Why: the same source as the scenario examples, and it is plainly made up, so no real capture can be mistaken for test data.

## 2026-12-10: Standard check scripts

Decided by Rob.

- **`scripts/test` and `scripts/lint`.** The tests and the lint and format check run through these two scripts. Why: the software factory's shared PR checks call the same script names in every project, so the checks and the ruleset are the same everywhere. One `scripts/check` script was the alternative.

## 2026-12-12: Tests with no scenario

Decided by Rob, from the findings of the build of PR Order #2 (issue #10).

- **`test_foundation_*`.** Tests written for a set-up PR Order that covers no scenario are named `test_foundation_` plus what they check, as the build of #2 did. Why: every test name still says where it comes from. Leaving the agent to choose each time was the alternative.
