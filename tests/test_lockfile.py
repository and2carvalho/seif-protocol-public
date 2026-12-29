"""Checks that requirements-dev.txt pins all declared test dependencies with SHA-256 hashes."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQ_IN = ROOT / "requirements-dev.in"
REQ_TXT = ROOT / "requirements-dev.txt"

_PKG_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]+\])?")
_PIN_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s\\]+)")
_HASH_RE = re.compile(r"--hash=sha256:[0-9a-f]{64}\b")


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _parse_input_packages(path: Path) -> set[str]:
    names: set[str] = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        match = _PKG_RE.match(line)
        if match:
            names.add(_normalize(match.group(1)))
    return names


def _parse_locked_packages(path: Path) -> dict[str, int]:
    """Return mapping of normalized package name -> count of sha256 hashes."""
    text = path.read_text(encoding="utf-8")
    # Join backslash-continued lines into logical requirement entries.
    entries: list[str] = []
    current = ""
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            if current and not stripped.startswith("#"):
                entries.append(current)
                current = ""
            continue
        if stripped.endswith("\\"):
            current += stripped[:-1] + " "
        else:
            current += stripped
            entries.append(current)
            current = ""
    if current:
        entries.append(current)

    packages: dict[str, int] = {}
    for entry in entries:
        match = _PIN_RE.match(entry)
        if not match:
            raise AssertionError(f"Unpinned requirement line in {path.name}: {entry!r}")
        name = _normalize(match.group(1))
        packages[name] = len(_HASH_RE.findall(entry))
    return packages


class LockfileTest(unittest.TestCase):
    def test_requirements_dev_lockfile_is_pinned_and_hashed(self) -> None:
        self.assertTrue(REQ_IN.is_file(), f"missing {REQ_IN}")
        self.assertTrue(REQ_TXT.is_file(), f"missing {REQ_TXT}")

        declared = _parse_input_packages(REQ_IN)
        self.assertTrue(declared, "requirements-dev.in must declare at least one dependency")

        locked = _parse_locked_packages(REQ_TXT)
        self.assertTrue(locked, "requirements-dev.txt must contain locked packages")

        missing = sorted(declared - set(locked))
        self.assertEqual(missing, [], f"missing from {REQ_TXT.name}: {missing}")

        unhashed = sorted(name for name, count in locked.items() if count == 0)
        self.assertEqual(unhashed, [], f"packages without sha256 hashes in {REQ_TXT.name}: {unhashed}")


if __name__ == "__main__":
    unittest.main()
