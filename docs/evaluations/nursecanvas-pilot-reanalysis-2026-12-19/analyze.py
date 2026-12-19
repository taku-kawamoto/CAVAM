#!/usr/bin/env python3
"""Recalculate the historical NurseCanvas pilot. No network or private files needed.

    python analyze.py             # standard library: JSON and sensitivity CSV
    python analyze.py --plot      # also regenerate the figure; requires matplotlib

The CSVs are a pseudonymized extraction, not a new experiment. Trial labels do
not establish equivalent tasks or randomized order. Savings are KB minus NC.
"""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read_csv(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def metrics(rows):
    kb = mean(row["keyboard_seconds"] for row in rows)
    nc = mean(row["nursecanvas_seconds"] for row in rows)
    return {
        "ordinal_comparisons": len(rows),
        "keyboard_mean_seconds": kb,
        "nursecanvas_mean_seconds": nc,
        "saving_mean_seconds": kb - nc,
        "reduction_percent_ratio_of_means": 100 * (kb - nc) / kb,
    }


def compute():
    participants = read_csv("participants.csv")
    by_id = {p["participant_id"]: p for p in participants}
    observations = read_csv("observations.csv")
    assert len(by_id) == len(participants), "Duplicate participant ID"
    seen = set()
    for row in observations:
        row["trial"] = int(row["trial"])
        for field in ("keyboard_seconds", "nursecanvas_seconds"):
            row[field] = float(row[field])
            assert row[field] > 0, "Duration must be positive"
        assert row["participant_id"] in by_id
        key = (row["participant_id"], row["trial"])
        assert key not in seen, "Duplicate participant/trial"
        seen.add(key)
    external_ids = [p["participant_id"] for p in participants if p["group"] == "external"]
    external = [r for r in observations if r["participant_id"] in external_ids]
    assert len(external_ids) == 2 and len(external) == 4
    assert all({r["trial"] for r in observations if r["participant_id"] == pid} == {1, 2}
               for pid in by_id)

    per_person = {}
    for pid in by_id:
        rows = sorted((r for r in observations if r["participant_id"] == pid),
                      key=lambda r: r["trial"])
        result = metrics(rows)
        result["group"] = by_id[pid]["group"]
        for field in ("keyboard_seconds", "nursecanvas_seconds"):
            delta = rows[1][field] - rows[0][field]
            result[field + "_trial2_minus_trial1"] = delta
            result[field + "_trial2_change_percent"] = 100 * delta / rows[0][field]
        per_person[pid] = result

    primary = metrics(external)
    primary["independent_participants"] = len(external_ids)
    primary["keyboard_total_seconds"] = sum(r["keyboard_seconds"] for r in external)
    primary["nursecanvas_total_seconds"] = sum(r["nursecanvas_seconds"] for r in external)
    primary["participant_saving_range_seconds"] = [
        min(per_person[p]["saving_mean_seconds"] for p in external_ids),
        max(per_person[p]["saving_mean_seconds"] for p in external_ids),
    ]
    primary["mean_participant_reduction_percent_different_estimand"] = mean(
        per_person[p]["reduction_percent_ratio_of_means"] for p in external_ids
    )
    ratings = [int(by_id[p]["recommendation_1_10"]) for p in external_ids]

    # Historical worksheet formulas: G = mean(C:D)-mean(E:F), M = G*20*15/60*58*30*12.
    original_annual = {p: per_person[p]["saving_mean_seconds"] * 20 * 15 / 60 * 58 * 30 * 12
                       for p in by_id}
    expected = {"P01": 6733800, "P02": 7203600, "DEV": 4959000}
    assert original_annual == expected, "Reconstruction differs from S01 source formulas"
    assert primary["saving_mean_seconds"] == 66.75

    # Illustrative inputs, not observed utilization rates or probability bounds.
    assumptions = [
        ("historical_full_coverage", 66.75, 20, 1.0, 0),
        ("trial1_full_coverage", 33.5, 20, 1.0, 0),
        ("trial2_full_coverage", 100.0, 20, 1.0, 0),
        ("half_record_volume", 66.75, 10, 1.0, 0),
        ("coverage_50pct", 66.75, 20, 0.5, 0),
        ("coverage_25pct", 66.75, 20, 0.25, 0),
        ("overhead_30s_full_coverage", 66.75, 20, 1.0, 30),
        ("overhead_30s_coverage_50pct", 66.75, 20, 0.5, 30),
        ("break_even_coverage_50pct", 66.75, 20, 0.5, 66.75),
        ("negative_coverage_50pct", 66.75, 20, 0.5, 90),
    ]
    scenarios = []
    for label, saving, volume, coverage, overhead in assumptions:
        records = 15 * 360 * volume * coverage
        annual_hours = records * (saving - overhead) / 3600
        scenarios.append({
            "scenario": label,
            "input_saving_seconds": saving,
            "records_per_bed_day": volume,
            "beds": 15,
            "days": 360,
            "combined_coverage_fraction": coverage,
            "extra_seconds_per_applicable_record": overhead,
            "applicable_records_per_year": records,
            "net_seconds_per_applicable_record": saving - overhead,
            "hours_per_year_before_fixed_overheads": annual_hours,
            "yen_per_minute_assumption": 58,
            "labor_cost_equivalent_yen_before_costs": annual_hours * 60 * 58,
        })
    assert scenarios[0]["labor_cost_equivalent_yen_before_costs"] == 6968700
    assert scenarios[-2]["hours_per_year_before_fixed_overheads"] == 0
    assert scenarios[-1]["hours_per_year_before_fixed_overheads"] < 0

    summary = {
        "analysis_date_jst": "2026-12-19",
        "scope": "Retrospective descriptive reconstruction; not a new trial or causal AI evaluation",
        "saving_sign_convention": "keyboard_seconds - nursecanvas_seconds; positive means less recorded NC time",
        "primary_external": primary,
        "external_by_trial": {str(t): metrics([r for r in external if r["trial"] == t]) for t in (1, 2)},
        "per_participant": per_person,
        "recommendation": {"scale": "1-10; nonstandard NPS field", "values": ratings,
                           "n": len(ratings), "mean": mean(ratings), "standard_nps": None},
        "source_candidate_rows_without_timings": 7,
        "original_formula_annual_yen_by_participant": original_annual,
        "cost_memo_assumptions": {"annual_yen": 6700000, "annual_hours": 1920,
                                  "derived_yen_per_hour": 6700000 / 1920,
                                  "derived_yen_per_minute": 6700000 / 1920 / 60,
                                  "worksheet_yen_per_minute": 58},
        "unmeasured": ["exact_trial_date", "task_equivalence", "input_text_length", "order",
                       "record_quality", "correction_time", "full_workflow_time", "clinical_outcomes",
                       "deployment_cost", "cash_savings", "tested_build", "AI_incremental_effect"],
    }
    (ROOT / "data" / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    with (ROOT / "data" / "sensitivity.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(scenarios[0]))
        writer.writeheader()
        writer.writerows(scenarios)
    return external, summary


def plot(external):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "svg.fonttype": "none", "svg.hashsalt": "nursecanvas-pilot-20261219"})
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 6.2), sharey=True)
    colors = {1: "#683B91", 2: "#127C77"}
    for ax, pid in zip(axes, ("P01", "P02")):
        for row in sorted((r for r in external if r["participant_id"] == pid), key=lambda r: r["trial"]):
            t = row["trial"]
            values = [row["keyboard_seconds"], row["nursecanvas_seconds"]]
            ax.plot([0, 1], values, color=colors[t], marker="o", markersize=8,
                    linewidth=2, linestyle="-" if t == 1 else "--")
            for x, value in enumerate(values):
                offset = -18 if (pid == "P02" and t == 1 and x == 0) else 10
                ax.annotate(f"{value:.0f} s", (x, value), xytext=(0, offset),
                            textcoords="offset points", ha="center", color=colors[t],
                            fontsize=11, fontweight="bold")
        ax.set(title=pid, xticks=[0, 1], xticklabels=["Keyboard", "NurseCanvas"],
               xlim=(-0.22, 1.22), ylim=(0, 355), yticks=range(0, 351, 50))
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Recorded input time (seconds)")
    fig.suptitle("Observed input times: 2 external participants", fontsize=17, fontweight="bold", y=0.98)
    fig.text(0.5, 0.91, "Two trials per participant; record quality and full workflow time were not documented.",
             ha="center", fontsize=11, color="#454545")
    fig.legend(handles=[Line2D([0], [0], color=colors[1], marker="o", label="Trial 1"),
                        Line2D([0], [0], color=colors[2], marker="o", linestyle="--",
                               label="Trial 2 (source header: after instruction)")],
               loc="lower center", bbox_to_anchor=(0.5, 0.115), ncol=2, frameon=False)
    fig.text(0.5, 0.055, "Source: S01, C3:F3 and C5:F5. Lines connect corresponding trial labels.\n"
             "Task equivalence and method order are unknown. These are descriptive observations, not causal effects.",
             ha="center", fontsize=9, color="#454545", linespacing=1.5)
    fig.subplots_adjust(top=0.82, bottom=0.25, left=0.09, right=0.97, wspace=0.16)
    directory = ROOT / "figures"
    directory.mkdir(exist_ok=True)
    fig.savefig(directory / "input-times.png", dpi=170, metadata={"Software": "NurseCanvas retrospective analysis"})
    fig.savefig(directory / "input-times.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", action="store_true", help="Also generate the chart using matplotlib")
    args = parser.parse_args()
    rows, result = compute()
    if args.plot:
        plot(rows)
    print(json.dumps(result["primary_external"], ensure_ascii=False, indent=2))
