#!/usr/bin/env python3
"""
update_slides_chart.py — sync BenchmarkChart.vue DATA and slides caption
from the latest (or specified) bench_apfd.py results.

Usage:
    python3 scripts/update_slides_chart.py                  # auto-pick latest run
    python3 scripts/update_slides_chart.py 20261008_223724  # specific run dir
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR  = Path(__file__).parent.resolve()
ROOT_DIR    = SCRIPT_DIR.parent
RESULTS_DIR = ROOT_DIR / "target" / "bench-apfd"
CHART_VUE   = ROOT_DIR / "talks" / "conference-20min" / "components" / "BenchmarkChart.vue"
SLIDES_MD   = ROOT_DIR / "talks" / "conference-20min" / "slides.md"


def pick_run_dir(arg: str | None) -> Path:
    if arg:
        d = RESULTS_DIR / arg
        if not d.is_dir():
            sys.exit(f"Run dir not found: {d}")
        return d
    candidates = sorted(
        (d for d in RESULTS_DIR.iterdir() if d.is_dir() and (d / "results.csv").exists()),
        key=lambda d: d.name,
    )
    if not candidates:
        sys.exit(f"No completed runs found in {RESULTS_DIR}")
    return candidates[-1]


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def stderr(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    import math
    m = mean(xs)
    variance = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return math.sqrt(variance / len(xs))


def load_csv(run_dir: Path) -> list[dict]:
    rows = []
    with open(run_dir / "results.csv", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def build_chart_data(rows: list[dict]) -> list[dict]:
    """Compute per-repo stats from ok rows, grouped by repo."""
    valid = [r for r in rows if r.get("status") == "ok"]
    by_repo: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
        by_repo[r["repo"]].append(r)

    data = []
    for repo in sorted(by_repo):
        rrows = by_repo[repo]
        at = [float(r["alpha_time_pct"]) for r in rrows if r.get("alpha_time_pct") not in ("", None, "nan")]
        ot = [float(r["order_time_pct"])  for r in rrows if r.get("order_time_pct")  not in ("", None, "nan")]
        n_tests = int(float(rrows[0]["n_tests"])) if rrows[0].get("n_tests") else 0

        n_synthetic = sum(1 for r in rrows if r["patch"].startswith("synthetic-"))
        n_real      = sum(1 for r in rrows if r["patch"].startswith("real-"))
        # Patches without a prefix are treated as real bugs
        n_real += sum(1 for r in rrows if not r["patch"].startswith(("synthetic-", "real-")))

        data.append({
            "repo":      repo,
            "tests":     n_tests,
            "alpha":     round(mean(at), 1) if at else 0.0,
            "alpha_se":  round(stderr(at), 1) if at else 0.0,
            "order":     round(mean(ot), 1) if ot else 0.0,
            "order_se":  round(stderr(ot), 1) if ot else 0.0,
            "n_patches": len(rrows),
            "n_synthetic": n_synthetic,
            "n_real":      n_real,
        })
    return data


def format_data_js(data: list[dict]) -> str:
    """Render the DATA array literal for BenchmarkChart.vue."""
    lines = ["const DATA = ["]
    for d in data:
        bug_note = ""
        if d["n_synthetic"] and d["n_real"]:
            bug_note = f"{d['n_synthetic']}S+{d['n_real']}R"
        elif d["n_synthetic"]:
            bug_note = f"{d['n_synthetic']} synthetic"
        elif d["n_real"]:
            bug_note = f"{d['n_real']} real"

        lines.append(
            f"  {{ repo: {repr(d['repo']) + ',':<30} tests: {d['tests']:>4}, "
            f"alpha: {d['alpha']:>5.1f}, alpha_se: {d['alpha_se']:>4.1f},  "
            f"order: {d['order']:>4.1f}, order_se: {d['order_se']:>4.1f} }},  "
            f"// {bug_note}"
        )
    lines.append("]")
    return "\n".join(lines)


def update_vue(data: list[dict]) -> None:
    text = CHART_VUE.read_text()
    new_data = format_data_js(data)
    # Replace from "const DATA = [" to the closing "]"
    updated = re.sub(
        r"const DATA = \[.*?\]",
        new_data,
        text,
        flags=re.DOTALL,
    )
    if updated == text:
        print("  BenchmarkChart.vue: no change needed")
        return
    CHART_VUE.write_text(updated)
    print(f"  BenchmarkChart.vue: updated DATA ({len(data)} repos)")


def build_caption(data: list[dict], run_dir: Path) -> str:
    repos = [d["repo"] for d in data]
    total_patches = sum(d["n_patches"] for d in data)
    total_synthetic = sum(d["n_synthetic"] for d in data)
    total_real = sum(d["n_real"] for d in data)

    bug_desc = f"{total_synthetic} synthetic + {total_real} real bugs"
    repo_list = ", ".join(repos)
    patches_note = f"{total_patches} patches total"
    return (
        f"  {bug_desc} · {repo_list} · "
        f"each bar = mean ± std error ({patches_note}, run {run_dir.name})"
    )


def update_slides(data: list[dict], run_dir: Path) -> None:
    text = SLIDES_MD.read_text()
    new_caption = build_caption(data, run_dir)
    updated = re.sub(
        r"(<div class=\"pull-quote mt-3\">\n).*?(\n</div>)",
        rf"\g<1>{new_caption}\g<2>",
        text,
        flags=re.DOTALL,
    )
    # Also update the speaker note line about synthetic bugs
    updated = re.sub(
        r"(- All bugs are ).*?(Reproducible:.*?)\n",
        rf"\g<1>{sum(d['n_synthetic'] for d in data)} synthetic + "
        rf"{sum(d['n_real'] for d in data)} real bugs "
        rf"(same methodology as Ekstazi/STARTS papers). \g<2>\n",
        updated,
    )
    if updated == text:
        print("  slides.md: no change needed")
        return
    SLIDES_MD.write_text(updated)
    print(f"  slides.md: updated caption and speaker note")


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    run_dir = pick_run_dir(arg)
    print(f"Using run: {run_dir.name}")

    rows = load_csv(run_dir)
    data = build_chart_data(rows)

    if not data:
        sys.exit("No 'ok' rows found in results.csv — benchmark may still be running or all patches failed.")

    print(f"  Repos: {[d['repo'] for d in data]}")
    print(f"  Patches: {sum(d['n_patches'] for d in data)} "
          f"({sum(d['n_synthetic'] for d in data)}S + {sum(d['n_real'] for d in data)}R)")

    update_vue(data)
    update_slides(data, run_dir)
    print("Done.")


if __name__ == "__main__":
    main()
