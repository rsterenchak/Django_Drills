#!/usr/bin/env python3
"""Check that the app is healthy and every bank entry is a fair drill.

A fair drill means:
  - the untouched app passes every test;
  - the entry's patch applies cleanly and edits no locked file;
  - with the patch applied, exactly the tests the entry lists fail;
  - taking the patch back out makes every test pass again;
  - the issue and the debrief are written, not left as templates;
  - its area is one the README and the Start drill workflow know about.

Exits with status 1 if anything is off. Run it before pushing a change to
app/ or bank/; the verify workflow runs it on every push as well.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

from common import (
    APP,
    LEVELS,
    ROOT,
    apply_patch,
    copy_app,
    is_locked,
    load_bank,
    patched_files,
    run_tests,
)

WORKFLOW = ROOT / ".github" / "workflows" / "start-drill.yml"
AREAS = ROOT / "bank" / "areas.json"


def workflow_categories():
    """The category choices offered by the start-drill workflow."""
    text = WORKFLOW.read_text()
    block = re.search(r"category:.*?options:\n((?:[ \t]+- [^\n]*\n)+)", text, re.S)
    options = {line.split("- ", 1)[1].strip().strip('"') for line in block.group(1).splitlines()}
    return options - {"any"}


def check_entry(entry, categories):
    """Return a list of problems with one entry; empty means it is fair."""
    problems = []
    folder = entry["dir"]
    patch = folder / "bug.patch"

    if entry.get("id") != folder.name:
        problems.append("meta.json id does not match the folder name")
    if entry.get("level") not in LEVELS:
        problems.append(f"level must be one of {LEVELS}")
    for area in entry.get("areas", [entry.get("category")]):
        if area not in categories:
            problems.append(f"area '{area}' is not listed in bank/areas.json; add it there")
    for name in ("ISSUE.md", "DEBRIEF.md"):
        doc = folder / name
        if not doc.exists():
            problems.append(f"{name} is missing")
        elif "TODO" in doc.read_text():
            problems.append(f"{name} still has TODO placeholders")

    locked = [f for f in patched_files(patch) if is_locked(f)]
    if locked:
        problems.append(f"patch edits locked files: {locked}")

    with tempfile.TemporaryDirectory() as tmp:
        app = copy_app(Path(tmp) / "app")
        failed = apply_patch(app, patch)
        if failed:
            problems.append(f"patch does not apply: {failed}")
            return problems

        failing, _ = run_tests(app)
        expected = sorted(entry.get("expect_fail", []))
        if not failing:
            problems.append("no test fails with the patch applied")
        elif failing != expected:
            extra = sorted(set(failing) - set(expected))
            missing = sorted(set(expected) - set(failing))
            if extra:
                problems.append(f"fails but is not listed: {extra}")
            if missing:
                problems.append(f"listed but does not fail: {missing}")

        failed = apply_patch(app, patch, reverse=True)
        if failed:
            problems.append(f"patch does not reverse: {failed}")
        else:
            still_failing, _ = run_tests(app)
            if still_failing:
                problems.append(f"tests still fail after the fix: {still_failing}")

    return problems


def main():
    failing, output = run_tests(APP)
    if failing:
        print("The untouched app has failing tests. Fix app/ before anything else:")
        for test in failing:
            print(f"  {test}")
        sys.exit(1)
    print("app/: every test passes")

    # The areas file is the list of record; the workflow's choices must match
    # it, or an area could be drilled from one place and not the other.
    categories = set(json.loads(AREAS.read_text()))
    offered = workflow_categories()
    if offered != categories:
        print("bank/areas.json and the category choices in start-drill.yml differ:")
        print(f"  only in areas.json: {sorted(categories - offered)}")
        print(f"  only in the workflow: {sorted(offered - categories)}")
        sys.exit(1)
    entries = load_bank()
    bad = 0
    for entry in entries:
        problems = check_entry(entry, categories)
        label = f"bank/{entry['dir'].name}  L{entry.get('level')}  {entry.get('category')}"
        if problems:
            bad += 1
            print(f"FAIL  {label}")
            for problem in problems:
                print(f"        {problem}")
        else:
            print(f"ok    {label}  ({len(entry['expect_fail'])} failing)")

    per_level = {level: sum(1 for e in entries if e.get("level") == level) for level in LEVELS}
    print("\nBank: " + ", ".join(f"level {l}: {n}" for l, n in per_level.items()))
    if bad:
        print(f"{bad} of {len(entries)} entries need attention.")
        sys.exit(1)
    print(f"All {len(entries)} entries are fair drills.")


if __name__ == "__main__":
    main()
