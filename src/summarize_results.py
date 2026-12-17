"""Build the ranking table (Table 2 of the paper) and per-criterion means
from saved evaluation results.

Usage:
    python src/summarize_results.py --results results/
"""

import argparse
import csv
import json
from pathlib import Path

CRITERIA = {
    "so_alignment_and_completeness": "Alignment",
    "measurability": "Measurability",
    "non_overlap": "Non-overlap",
    "cross_course_usability": "Cross-course",
    "specificity_clarity_single_skill_focus": "Specificity",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=Path("results"))
    args = parser.parse_args()

    mapping = json.loads((args.results / "set_mapping.json").read_text())
    evaluations = json.loads((args.results / "all_model_evaluations.json").read_text())

    rows = {}
    for judge, result in evaluations.items():
        for ev in result["evaluations"]:
            row = rows.setdefault(ev["set_id"], {"totals": [], "judges": [],
                                                 **{c: [] for c in CRITERIA}})
            row["totals"].append(ev["total_score_out_of_50"])
            row["judges"].append(judge)
            for c in CRITERIA:
                row[c].append(ev["scores"][c])

    def mean(xs):
        return sum(xs) / len(xs)

    ranked = sorted(rows.items(), key=lambda kv: -mean(kv[1]["totals"]))
    out_rows = []
    print(f"{'Rank':<5}{'Source':<15}{'Set':<7}{'Mean /50':>9}  " +
          "  ".join(f"{v:>13}" for v in CRITERIA.values()) + "  Judges")
    for rank, (set_id, r) in enumerate(ranked, 1):
        crit = {CRITERIA[c]: round(mean(r[c]), 2) for c in CRITERIA}
        print(f"{rank:<5}{mapping[set_id]:<15}{set_id:<7}{mean(r['totals']):>9.1f}  " +
              "  ".join(f"{v:>13.1f}" for v in crit.values()) + "  " + ", ".join(r["judges"]))
        out_rows.append({"rank": rank, "source": mapping[set_id], "set_id": set_id,
                         "mean_total_out_of_50": round(mean(r["totals"]), 2),
                         **crit, "judges": "; ".join(r["judges"])})

    path = args.results / "summary.csv"
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_rows[0].keys())
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"\nSaved {path}")


if __name__ == "__main__":
    main()
