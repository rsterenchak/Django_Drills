#!/usr/bin/env python3
"""Build one drill: the app with a bank bug applied, ready to be a branch.

    python tools/make_drill.py --level 2 --out /tmp/drill
    python tools/make_drill.py --level any --category middleware --out /tmp/drill
    python tools/make_drill.py --id 3fa9 --out /tmp/drill

Picks an entry you have not been dealt yet at that level, falling back to the
one you saw longest ago. The output folder holds everything the drill branch
needs and nothing that gives the answer away in plain text.

With --record the pick is appended to bank/dealt.json. With --github-output
the branch name and a summary are written for the start-drill workflow.

With --discard-open, every drill that was dealt but never finished is put
back first: it leaves bank/dealt.json, so it counts as unseen again, and its
branch is listed for the workflow to delete. The new pick avoids the drills
just put back whenever the bank has another that matches.
"""

import argparse
import base64
import hashlib
import json
import os
import random
import shutil
import sys
import tempfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

from common import (
    DEALT,
    LOCKED,
    ROOT,
    apply_patch,
    copy_app,
    is_open,
    load_bank,
    load_dealt,
    load_results,
)

TEMPLATES = ROOT / "tools" / "drill_template"
TIME_LIMIT_MINUTES = 60


def pick(entries, dealt, level, category, bug_id, avoid=()):
    """Choose an entry. Returns (entry, is_repeat, unseen_left_after).

    `avoid` holds ids to steer away from: they are only picked when nothing
    else matches.
    """
    if bug_id:
        match = [e for e in entries if e["id"] == bug_id]
        if not match:
            sys.exit(f"No bank entry with id {bug_id}.")
        return match[0], bug_id in {d["id"] for d in dealt}, None

    pool = entries
    if level != "any":
        pool = [e for e in pool if e["level"] == int(level)]
    if category != "any":
        # A drill with several bugs matches any of the areas it touches.
        pool = [e for e in pool if category in e.get("areas", [e["category"]])]
    if not pool:
        have = sorted({(e["level"], a) for e in entries for a in e.get("areas", [e["category"]])})
        listing = ", ".join(f"L{l} {c}" for l, c in have)
        sys.exit(f"No bank entry for level={level}, category={category}. The bank has: {listing}")

    last_dealt = {}
    for record in dealt:
        last_dealt[record["id"]] = record["at"]
    unseen = [e for e in pool if e["id"] not in last_dealt]
    fresh = [e for e in unseen if e["id"] not in avoid]
    if fresh:
        return random.choice(fresh), False, len(unseen) - 1
    if unseen:
        return random.choice(unseen), False, len(unseen) - 1
    oldest = min(pool, key=lambda e: last_dealt[e["id"]])
    return oldest, True, 0


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locked_hashes(app):
    """Hash every locked file, so the drill can tell if a test was edited."""
    hashes = {}
    for rule in LOCKED:
        target = app / rule
        files = sorted(target.rglob("*.py")) if target.is_dir() else [target]
        for file in files:
            hashes[file.relative_to(app).as_posix()] = sha256(file)
    return hashes


def encode(payload):
    """Pack the answer so it cannot be read by opening the file."""
    raw = json.dumps(payload).encode()
    return base64.b64encode(zlib.compress(raw)).decode()


def build(entry, out):
    folder = entry["dir"]
    with tempfile.TemporaryDirectory() as tmp:
        app = copy_app(Path(tmp) / "app")
        fix = (folder / "bug.patch").read_text()
        failed = apply_patch(app, folder / "bug.patch")
        if failed:
            sys.exit(f"bank/{entry['id']} does not apply: {failed}")
        if out.exists():
            shutil.rmtree(out)
        shutil.move(str(app), str(out))

    issue = (folder / "ISSUE.md").read_text().strip()
    readme = (TEMPLATES / "README.md").read_text()
    readme = readme.replace("{{TITLE}}", entry["title"])
    readme = readme.replace("{{ISSUE}}", issue)
    readme = readme.replace("{{LEVEL}}", str(entry["level"]))
    readme = readme.replace("{{MINUTES}}", str(TIME_LIMIT_MINUTES))
    (out / "README.md").write_text(readme)

    shutil.copy(TEMPLATES / "drill", out / "drill")
    os.chmod(out / "drill", 0o755)
    shutil.copytree(TEMPLATES / "devcontainer", out / ".devcontainer")
    os.chmod(out / ".devcontainer" / "setup.sh", 0o755)

    hidden = out / ".drill"
    hidden.mkdir()
    (hidden / "meta.json").write_text(
        json.dumps(
            {
                "id": entry["id"],
                "level": entry["level"],
                "title": entry["title"],
                "minutes": TIME_LIMIT_MINUTES,
                "locked": locked_hashes(out),
            },
            indent=2,
        )
        + "\n"
    )
    (hidden / "key").write_text(
        encode(
            {
                # A drill with several bugs lists every area they sit in.
                "category": ", ".join(entry.get("areas", [entry["category"]])),
                "debrief": (folder / "DEBRIEF.md").read_text().strip(),
                # The bug's patch, applied in reverse, is the reference fix.
                "bug_patch": fix,
            }
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--level", default="any", help="1-4, or any")
    parser.add_argument("--category", default="any")
    parser.add_argument("--id", help="deal this exact entry")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--record", action="store_true", help="append the pick to bank/dealt.json")
    parser.add_argument("--github-output", action="store_true")
    parser.add_argument(
        "--discard-open",
        action="store_true",
        help="put back every dealt drill that has no result, then deal",
    )
    args = parser.parse_args()

    entries = load_bank()
    dealt = load_dealt()

    discarded = []
    if args.discard_open:
        results = load_results()
        discarded = [record for record in dealt if is_open(record, results)]
        dealt = [record for record in dealt if not is_open(record, results)]

    entry, repeat, unseen_left = pick(
        entries, dealt, args.level, args.category, args.id,
        avoid={record["id"] for record in discarded},
    )
    build(entry, args.out.resolve())

    branch = f"drill/L{entry['level']}-{entry['id']}"
    # If the only match was a drill just put back, its branch is reused for
    # the new deal and must not be deleted.
    stale_branches = sorted({r["branch"] for r in discarded} - {branch})
    if args.record:
        dealt.append(
            {
                "id": entry["id"],
                "level": entry["level"],
                "branch": branch,
                "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        )
        DEALT.write_text(json.dumps({"dealt": dealt}, indent=2) + "\n")

    notes = []
    if discarded:
        count = len(discarded)
        notes.append(f"Put back {count} unfinished drill{'s' if count != 1 else ''}.")
    if repeat:
        notes.append(
            "You have already seen every drill that matches, so this one is a repeat. "
            "The bank needs a refill at this level."
        )
    elif unseen_left == 0:
        notes.append("That was the last unseen drill that matches. Time to refill the bank.")
    elif unseen_left is not None and unseen_left <= 2:
        notes.append(f"Only {unseen_left} unseen drill(s) left that match.")

    print(f"Dealt level {entry['level']}: {entry['title']}")
    print(f"Branch: {branch}")
    for note in notes:
        print(note)

    if args.github_output:
        with open(os.environ["GITHUB_OUTPUT"], "a") as handle:
            handle.write(f"branch={branch}\n")
            handle.write(f"title={entry['title']}\n")
            handle.write(f"level={entry['level']}\n")
            handle.write(f"note={' '.join(notes)}\n")
            handle.write(f"stale_branches={' '.join(stale_branches)}\n")


if __name__ == "__main__":
    main()
