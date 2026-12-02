#!/usr/bin/env python3
"""Turn the edits in your working tree into a bank entry.

Break the app by editing files under app/, then run:

    python tools/capture_bug.py --level 2 --category middleware \
        --title "Nobody can create an event"

The script saves your edits as a patch, runs the suite to record which tests
the bug breaks, writes the entry under bank/<id>/, and puts app/ back the way
it was. Fill in the entry's ISSUE.md and DEBRIEF.md afterwards, then run
tools/verify_bank.py.
"""

import argparse
import json
import secrets
import subprocess
import sys

from common import APP, BANK, LEVELS, ROOT, is_locked, load_bank, patched_files, run_tests

ISSUE_TEMPLATE = """\
TODO: the report, as a user or a teammate would write it. Describe what they
see, never where the bug is.

### Steps to reproduce

TODO

### Expected

TODO
"""

DEBRIEF_TEMPLATE = """\
## Where an efficient start looks

TODO: the first thing to read and what in it points onward.

## The trail

TODO: failing test -> ... -> the cause, one hop per line.

## The cause

TODO

## The fix

TODO

## What to take away

TODO: the habit that finds this class of bug faster next time.
"""


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--level", type=int, choices=LEVELS, required=True)
    parser.add_argument("--category", required=True, help="one word: routing, middleware, ...")
    parser.add_argument("--title", required=True, help="the issue title shown in the drill")
    args = parser.parse_args()

    untracked = git("ls-files", "--others", "--exclude-standard", "--", "app").stdout.split()
    if untracked:
        sys.exit(f"New files under app/ are not supported; a bug edits existing code: {untracked}")

    # Paths in the patch are relative to app/, so it applies inside a drill,
    # where the app sits at the top of the branch.
    patch = git("diff", "--relative=app", "--", "app").stdout
    if not patch.strip():
        sys.exit("No edits under app/. Break something first, then run this again.")

    patch_path = ROOT / ".capture.patch"
    patch_path.write_text(patch)
    try:
        locked = [f for f in patched_files(patch_path) if is_locked(f)]
        if locked:
            sys.exit(f"The bug edits files a drill keeps locked: {locked}")

        failing, output = run_tests(APP)
        if not failing:
            sys.exit("Every test still passes, so there is nothing to fix. Not captured.")

        taken = {entry["id"] for entry in load_bank()}
        bug_id = secrets.token_hex(2)
        while bug_id in taken:
            bug_id = secrets.token_hex(2)

        entry_dir = BANK / bug_id
        entry_dir.mkdir(parents=True)
        (entry_dir / "bug.patch").write_text(patch)
        (entry_dir / "meta.json").write_text(
            json.dumps(
                {
                    "id": bug_id,
                    "level": args.level,
                    "category": args.category,
                    "title": args.title,
                    "expect_fail": failing,
                },
                indent=2,
            )
            + "\n"
        )
        (entry_dir / "ISSUE.md").write_text(ISSUE_TEMPLATE)
        (entry_dir / "DEBRIEF.md").write_text(DEBRIEF_TEMPLATE)
    finally:
        patch_path.unlink()

    git("checkout", "--", "app")

    print(f"Captured bank/{bug_id}/ (level {args.level}, {args.category}).")
    print(f"It breaks {len(failing)} test(s):")
    for test in failing:
        print(f"  {test}")
    print("app/ is restored. Now write ISSUE.md and DEBRIEF.md, then run tools/verify_bank.py.")


if __name__ == "__main__":
    main()
