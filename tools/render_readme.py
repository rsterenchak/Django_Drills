#!/usr/bin/env python3
"""Rewrite the generated sections of the README.

Two sections are rebuilt from data and never edited by hand:

  Results    from the files in results/, one per finished drill
  Coverage   from the bank: which areas of the code have drills, and how many

Each sits between a pair of markers in README.md. The Update README workflow
runs this whenever results/ or bank/ changes.
"""

import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
BANK = ROOT / "bank"
AREAS = BANK / "areas.json"
README = ROOT / "README.md"

# Drills run in Codespaces, which keep UTC. Dates are shown in this zone so
# an evening drill is not listed under the next day.
DISPLAY_ZONE = ZoneInfo("America/Los_Angeles")

# How many drills the log table shows. Older ones stay in results/.
LOG_ROWS = 30

# An area needs this many finished drills before it is called strong or weak.
# Fewer than that and one bad day would decide the label.
MIN_FOR_STANDING = 3


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def load_results():
    """Every result, newest first."""
    results = [json.loads(path.read_text()) for path in RESULTS.glob("*.json")]
    return sorted(results, key=lambda r: r["finished_at"], reverse=True)


def load_bank():
    return [json.loads(path.read_text()) for path in sorted(BANK.glob("*/meta.json"))]


def entry_areas(entry):
    """The areas a bank entry sits in. A drill with several bugs lists them all."""
    return entry.get("areas", [entry["category"]])


def result_areas(result):
    return [area.strip() for area in result["area"].split(",")]


def solved_in_time(result):
    return result["outcome"] == "solved" and result["within_limit"]


def clean(result):
    """Solved inside the limit without a hint: the only outcome that counts as knowing it."""
    return solved_in_time(result) and not result["hint_used"]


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


def median_solve(results):
    # Times only mean something for drills that were actually solved.
    times = [r["seconds"] for r in results if r["outcome"] == "solved"]
    return clock(int(statistics.median(times))) if times else "–"


def level_table(results):
    lines = [
        "| Level | Finished | Solved in time | Median solve | Best solve |",
        "|---|---|---|---|---|",
    ]
    for level in sorted({r["level"] for r in results}):
        at_level = [r for r in results if r["level"] == level]
        times = [r["seconds"] for r in at_level if r["outcome"] == "solved"]
        best = clock(min(times)) if times else "–"
        in_time = sum(1 for r in at_level if solved_in_time(r))
        lines.append(
            f"| {level} | {len(at_level)} | {in_time} | {median_solve(at_level)} | {best} |"
        )
    return lines


def standing(finished, clean_count):
    """Label an area from its share of clean solves."""
    if finished < MIN_FOR_STANDING:
        return "Too few to tell"
    share = clean_count / finished
    if share >= 0.75:
        return "Strong"
    if share <= 0.4:
        return "Weak"
    return "Mixed"


def area_table(results):
    """One row per area that has a finished drill, weakest first."""
    rows = []
    for area in sorted({a for r in results for a in result_areas(r)}):
        in_area = [r for r in results if area in result_areas(r)]
        clean_count = sum(1 for r in in_area if clean(r))
        rows.append(
            {
                "area": area,
                "finished": len(in_area),
                "clean": clean_count,
                "gave_up": sum(1 for r in in_area if r["outcome"] != "solved"),
                "median": median_solve(in_area),
                "standing": standing(len(in_area), clean_count),
            }
        )
    # Areas with a label come first, lowest share of clean solves on top;
    # areas still waiting for enough drills follow.
    rows.sort(
        key=lambda row: (
            row["standing"] == "Too few to tell",
            row["clean"] / row["finished"],
            row["area"],
        )
    )
    lines = [
        "| Area | Finished | Clean solves | Gave up | Median solve | Standing |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['area']} | {row['finished']} | {row['clean']} | {row['gave_up']} "
            f"| {row['median']} | {row['standing']} |"
        )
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


def render_results(results):
    if not results:
        return "No drills finished yet. The first result appears here about a minute after `./drill done`."

    in_time = sum(1 for r in results if solved_in_time(r))
    drills = "drill" if len(results) == 1 else "drills"
    lines = [f"**{len(results)} {drills} finished, {in_time} solved inside the limit.**", ""]
    lines += level_table(results)
    lines += ["", "### Strong and weak areas", ""]
    lines += [
        "Weakest first. A clean solve is inside the limit with no hint. An area "
        f"gets a standing after {MIN_FOR_STANDING} finished drills: strong at three "
        "clean solves in four or better, weak at two in five or worse.",
        "",
    ]
    lines += area_table(results)
    lines += ["", "### Log", "", "Most recent first.", ""]
    lines += log_table(results)
    if len(results) > LOG_ROWS:
        lines += ["", f"Showing the latest {LOG_ROWS} of {len(results)}. Every result is in [`results/`](results/)."]
    return "\n".join(lines)


def render_coverage(bank, results):
    """What the bank can drill: one row per area, with how many drills it has.

    Counts are per area and per level but never both at once. A table of
    areas by level would say where to look before a drill has started.
    """
    areas = json.loads(AREAS.read_text())
    finished_ids = {
        area: {r["id"] for r in results if area in result_areas(r)} for area in areas
    }

    lines = [
        "| Area | Where it is | What goes wrong there | Drills | Finished |",
        "|---|---|---|---|---|",
    ]
    for area, info in areas.items():
        in_bank = sum(1 for entry in bank if area in entry_areas(entry))
        count = str(in_bank) if in_bank else "none yet"
        lines.append(
            f"| {area} | `{info['where']}` | {info['bugs']} | {count} | {len(finished_ids[area])} |"
        )

    per_level = ", ".join(
        f"level {level}: {sum(1 for e in bank if e['level'] == level)}"
        for level in sorted({e["level"] for e in bank})
    )
    lines += ["", f"{len(bank)} drills in the bank ({per_level})."]
    lines += ["A drill with several bugs is counted under each area it touches."]
    return "\n".join(lines)


def replace_section(readme, name, body):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        sys.exit(f"README.md must contain {start} and {end} exactly once each.")
    before, rest = readme.split(start)
    _, after = rest.split(end)
    return f"{before}{start}\n{body}\n{end}{after}"


def main():
    results = load_results()
    readme = README.read_text()
    readme = replace_section(readme, "results", render_results(results))
    readme = replace_section(readme, "coverage", render_coverage(load_bank(), results))
    README.write_text(readme)


if __name__ == "__main__":
    main()
