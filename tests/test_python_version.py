import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).parent.parent
PINNED = "3.13.18"


def test_foundation_python_version_file_names_exact_version():
    assert (ROOT / ".python-version").read_text().strip() == PINNED


def test_foundation_pyproject_allows_only_python_3_13():
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert pyproject["project"]["requires-python"] == "==3.13.*"


def test_foundation_lock_file_allows_only_python_3_13():
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    assert lock["requires-python"] == "==3.13.*"


def test_foundation_running_python_is_3_13():
    assert sys.version_info[:2] == (3, 13)
