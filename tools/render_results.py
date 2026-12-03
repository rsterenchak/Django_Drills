#!/usr/bin/env python3
"""Rewrite the Results section of the README from the files in results/.

Each finished drill adds one JSON file to results/. This script reads them
all and replaces whatever sits between the two result markers in README.md,
so the section is always rebuilt from the full record and never edited by
hand. The Update results workflow runs it whenever results/ changes.
"""

import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
README = ROOT / "README.md"

START = "<!-- results:start -->"
END = "<!-- results:end -->"

# Drills run in Codespaces, which keep UTC. Dates are shown in this zone so
# an evening drill is not listed under the next day.
DISPLAY_ZONE = ZoneInfo("America/Los_Angeles")

# How many drills the log table shows. Older ones stay in results/.
LOG_ROWS = 30


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def load():
    """Every result, newest first."""
    results = [json.loads(path.read_text()) for path in RESULTS.glob("*.json")]
    return sorted(results, key=lambda r: r["finished_at"], reverse=True)


def solved_in_time(result):
    return result["outcome"] == "solved" and result["within_limit"]


def outcome(result):
    if result["outcome"] != "solved":
        return "Gave up"
    parts = ["Solved"]
    if not result["within_limit"]:
        parts.append("over time")
    if result["hint_used"]:
        parts.append("with a hint")
    return ", ".join(parts)


def local_date(result):
    stamp = datetime.strptime(result["finished_at"], "%Y-%m-%dT%H:%M:%SZ")
    return stamp.replace(tzinfo=timezone.utc).astimezone(DISPLAY_ZONE).strftime("%Y-%m-%d")


def level_table(results):
    lines = [
        "| Level | Finished | Solved in time | Median solve | Best solve |",
        "|---|---|---|---|---|",
    ]
    for level in sorted({r["level"] for r in results}):
        at_level = [r for r in results if r["level"] == level]
        # Times only mean something for drills that were actually solved.
        times = [r["seconds"] for r in at_level if r["outcome"] == "solved"]
        median = clock(int(statistics.median(times))) if times else "–"
        best = clock(min(times)) if times else "–"
        in_time = sum(1 for r in at_level if solved_in_time(r))
        lines.append(f"| {level} | {len(at_level)} | {in_time} | {median} | {best} |")
    return lines


def log_table(results):
    lines = [
        "| Date | Level | Drill | Area | Time | Test runs | Outcome |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results[:LOG_ROWS]:
        title = r["title"].replace("|", "\\|")
        lines.append(
            f"| {local_date(r)} | {r['level']} | {title} | {r['area']} "
            f"| {clock(r['seconds'])} | {r['test_runs']} | {outcome(r)} |"
        )
    return lines


def render(results):
    if not results:
        return "No drills finished yet. The first result appears here about a minute after `./drill done`."

    in_time = sum(1 for r in results if solved_in_time(r))
    drills = "drill" if len(results) == 1 else "drills"
    lines = [f"**{len(results)} {drills} finished, {in_time} solved inside the limit.**", ""]
    lines += level_table(results)
    lines += ["", "Most recent first:", ""]
    lines += log_table(results)
    if len(results) > LOG_ROWS:
        lines += ["", f"Showing the latest {LOG_ROWS} of {len(results)}. Every result is in [`results/`](results/)."]
    return "\n".join(lines)


def main():
    readme = README.read_text()
    if readme.count(START) != 1 or readme.count(END) != 1:
        sys.exit(f"README.md must contain {START} and {END} exactly once each.")
    before, rest = readme.split(START)
    _, after = rest.split(END)
    README.write_text(f"{before}{START}\n{render(load())}\n{END}{after}")


if __name__ == "__main__":
    main()
