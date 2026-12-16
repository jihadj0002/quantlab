#!/usr/bin/env python
"""QuantLab environment diagnostics.

Prints a status table for the local toolchain so every contributor can see at a
glance whether the machine is ready to build and run QuantLab.

Run with:  venv/bin/python scripts/doctor.py   (or `make doctor`)
"""

from __future__ import annotations

import importlib.util
import platform
import shutil
import socket
import sqlite3
import subprocess
import sys
from dataclasses import dataclass

OK = "OK"
WARN = "WARN"
FAIL = "FAIL"


@dataclass
class Check:
    name: str
    status: str
    detail: str


def _git_version() -> str | None:
    if not shutil.which("git"):
        return None
    try:
        out = subprocess.run(
            ["git", "--version"], capture_output=True, text=True, timeout=5, check=False
        )
        return out.stdout.strip() or None
    except OSError, subprocess.SubprocessError:
        return None


def _redis_reachable(host: str = "127.0.0.1", port: int = 6379) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def collect() -> list[Check]:
    checks: list[Check] = []

    py = platform.python_version()
    py_ok = sys.version_info >= (3, 12)
    checks.append(
        Check(
            "Python",
            OK if py_ok else FAIL,
            f"{py} ({platform.python_implementation()}) at {sys.executable}",
        )
    )

    in_venv = sys.prefix != sys.base_prefix
    checks.append(
        Check(
            "Virtualenv",
            OK if in_venv else WARN,
            "active" if in_venv else "not active (run via venv/bin/python or `make doctor`)",
        )
    )

    checks.append(Check("Sqlite", OK, f"libsqlite {sqlite3.sqlite_version}"))

    if importlib.util.find_spec("django") is not None:
        import django

        checks.append(Check("Django", OK, django.get_version()))
    else:
        checks.append(Check("Django", WARN, "not installed (run `make install`)"))

    git = _git_version()
    checks.append(Check("Git", OK if git else WARN, git or "not found on PATH"))

    redis_up = _redis_reachable()
    checks.append(
        Check(
            "Redis",
            OK if redis_up else WARN,
            "reachable on 127.0.0.1:6379" if redis_up else "not running (optional until jobs)",
        )
    )

    return checks


def render(checks: list[Check]) -> int:
    name_w = max(len(c.name) for c in checks)
    print("QuantLab — environment diagnostics")
    print("=" * (name_w + 12 + 40))
    failures = 0
    for c in checks:
        if c.status == FAIL:
            failures += 1
        print(f"  {c.name.ljust(name_w)}  [{c.status:<4}]  {c.detail}")
    print("=" * (name_w + 12 + 40))
    if failures:
        print(f"{failures} blocking issue(s) found.")
    else:
        print("Environment looks ready.")
    return 1 if failures else 0


def main() -> int:
    return render(collect())


if __name__ == "__main__":
    raise SystemExit(main())
