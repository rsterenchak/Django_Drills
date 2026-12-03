"""Shared helpers for the bank tools."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
BANK = ROOT / "bank"
DEALT = BANK / "dealt.json"
RESULTS = ROOT / "results"

LEVELS = [1, 2, 3, 4]

# What a drill must leave untouched: a bug that lives in one of these could
# only be fixed by editing the tests.
LOCKED = ["events/tests/", "conftest.py", "pytest.ini"]

SUMMARY_LINE = re.compile(r"^(FAILED|ERROR) (\S+)")


def is_locked(path):
    return any(path == rule or path.startswith(rule) for rule in LOCKED)


def run_tests(app_dir):
    """Run the suite in app_dir. Returns (sorted failing test ids, raw output)."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--tb=no", "-rfE", "-p", "no:cacheprovider"],
        cwd=app_dir,
        capture_output=True,
        text=True,
    )
    output = result.stdout + result.stderr
    failing = sorted(
        {m.group(2) for line in output.splitlines() if (m := SUMMARY_LINE.match(line))}
    )
    if result.returncode != 0 and not failing:
        # Pytest could not even start (a syntax error in conftest, say).
        failing = ["<suite did not run>"]
    return failing, output


def copy_app(dest):
    shutil.copytree(
        APP,
        dest,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "db.sqlite3", ".pytest_cache"),
    )
    return dest


def apply_patch(app_dir, patch_file, reverse=False):
    """Apply a bank patch inside app_dir. Returns an error string, or None."""
    command = ["git", "apply", "--whitespace=nowarn"]
    if reverse:
        command.append("--reverse")
    result = subprocess.run(
        command + [str(patch_file)], cwd=app_dir, capture_output=True, text=True
    )
    return result.stderr.strip() or "git apply failed" if result.returncode else None


def patched_files(patch_file):
    files = []
    for line in Path(patch_file).read_text().splitlines():
        if line.startswith("+++ b/"):
            files.append(line[len("+++ b/"):])
    return files


def load_bank():
    """Every bank entry as a dict, with its folder under `dir`."""
    entries = []
    for meta in sorted(BANK.glob("*/meta.json")):
        entry = json.loads(meta.read_text())
        entry["dir"] = meta.parent
        entries.append(entry)
    return entries


def load_dealt():
    if DEALT.exists():
        return json.loads(DEALT.read_text())["dealt"]
    return []


def load_results():
    return [json.loads(path.read_text()) for path in sorted(RESULTS.glob("*.json"))]


def is_open(record, results):
    """True when a dealt drill has no result yet.

    A result only closes a deal made before it, so a drill that was finished
    once and then dealt again as a repeat counts as open again.
    """
    return not any(
        r["id"] == record["id"] and r["finished_at"] >= record["at"] for r in results
    )
