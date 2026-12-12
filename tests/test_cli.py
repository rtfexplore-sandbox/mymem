import tomllib
from pathlib import Path

import mymem
from mymem import cli


def test_foundation_version_matches_pyproject():
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    declared = tomllib.loads(pyproject.read_text())["project"]["version"]
    assert mymem.__version__ == declared


def test_foundation_main_runs_and_exits_zero():
    assert cli.main([]) == 0
