"""Approved-packages check: run by the PR checks on every pull request.

Fails if pyproject.toml names a package that is not in the Packages table of
input-docs/architecture.md. Only packages named directly in pyproject.toml are
checked; the packages they pull in are left to GitHub's dependency review.

Usage: python scripts/check_packages.py [pyproject.toml] [input-docs/architecture.md]
Standard library only, so it runs before anything is installed.
"""

import re
import sys
import tomllib
from pathlib import Path

PACKAGES_HEADING = "## Packages"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class TableNotFound(Exception):
    """The Packages table is missing from the architecture document."""


def normalize(name: str) -> str:
    """Compare package names the way Python's packaging tools do (PEP 503)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def requirement_name(requirement: str) -> str:
    """The package name at the start of a requirement such as 'ruff>=0.5'."""
    match = NAME.match(requirement.strip())
    if not match:
        raise ValueError(f"can't read a package name from {requirement!r}")
    return normalize(match.group())


def approved_packages(architecture: Path) -> set[str]:
    """The first column of the table under '## Packages'."""
    names: set[str] = set()
    in_section = False
    rows_seen = 0
    for line in architecture.read_text().splitlines():
        if line.startswith("## "):
            in_section = line.strip() == PACKAGES_HEADING
            continue
        if not in_section or not line.startswith("|"):
            continue
        rows_seen += 1
        if rows_seen <= 2:  # the header row and the |---| row
            continue
        first_cell = line.strip("|").split("|")[0]
        names.add(normalize(first_cell.strip().strip("`")))
    if not names:
        raise TableNotFound(f"no Packages table under '{PACKAGES_HEADING}'")
    return names


def declared_packages(pyproject: Path) -> set[str]:
    """Every package pyproject.toml names directly (none if there is no file yet)."""
    if not pyproject.exists():
        return set()
    data = tomllib.loads(pyproject.read_text())
    project = data.get("project", {})
    requirements = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        requirements += group
    for group in data.get("dependency-groups", {}).values():
        requirements += [r for r in group if isinstance(r, str)]  # skip include-group
    requirements += data.get("build-system", {}).get("requires", [])
    return {requirement_name(r) for r in requirements}


def main(argv: list[str]) -> int:
    pyproject = Path(argv[0] if len(argv) > 0 else "pyproject.toml")
    architecture = Path(argv[1] if len(argv) > 1 else "input-docs/architecture.md")
    not_approved = sorted(
        declared_packages(pyproject) - approved_packages(architecture)
    )
    if not_approved:
        print(
            f"Not in the Packages table of {architecture}: {', '.join(not_approved)}",
            file=sys.stderr,
        )
        print(
            "A package is added to that table first, by a change to the document.",
            file=sys.stderr,
        )
        return 1
    print(f"All packages in {pyproject} are approved.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
