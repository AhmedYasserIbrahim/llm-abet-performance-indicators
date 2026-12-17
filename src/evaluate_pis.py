"""Blind cross-evaluation of PI sets by three LLM judges.

1. The PI sets are shuffled and relabelled Set A, Set B, ... with a fixed
   seed. Source names never appear in a prompt.
2. Each judge scores every set except the one it generated, on five
   criteria (1-10 each, 50 in total), and returns JSON.
3. Scores are written per judge and per set. The set-to-source mapping is
   saved separately.

Usage:
    python src/evaluate_pis.py --pi-dir pi_sets/ --out results/
"""

import argparse
import random
from pathlib import Path

from common import (ABET_STUDENT_OUTCOMES, ask_claude, ask_gemini, ask_openai,
                    extract_json, save_json)

# Source name -> file in --pi-dir. The CEE set is the institutional
# reference written by the PSU Civil and Environmental Engineering program.
PI_SET_FILES = {
    "ChatGPT": "chatgpt.txt",
    "Claude": "claude.txt",
    "Gemini": "gemini.txt",
    "CEE reference": "cee_reference.txt",
}

# Each judge, and the source whose set it must not score.
JUDGES = {
    "ChatGPT": (lambda p: extract_json(ask_openai(p)), "ChatGPT"),
    "Claude": (lambda p: extract_json(ask_claude(p)), "Claude"),
    "Gemini": (lambda p: extract_json(ask_gemini(p, json_output=True)), "Gemini"),
}

CRITERIA = [
    "so_alignment_and_completeness",
    "measurability",
    "non_overlap",
    "cross_course_usability",
    "specificity_clarity_single_skill_focus",
]


def evaluation_prompt(pi_sets_text: str) -> str:
    return f"""
Act as an ABET assessment specialist.

Evaluate the following Performance Indicator (PI) sets based on the ABET Student Outcomes and the scoring criteria below.

ABET Student Outcomes:
{ABET_STUDENT_OUTCOMES}

Scoring criteria:
Score each PI set from 1 to 10 on each criterion.

1 = very weak
10 = excellent

Important evaluation rule:
Evaluate only the content and assessment quality of the PIs. Do not reward or penalize any PI set based on formatting, layout, numbering style, table structure, bullet style, wording order, or visual presentation. Formatting differences should not affect the score unless they make the actual PI content unclear or incomplete.

Criteria:
1. SO alignment and completeness:
The PIs clearly align with the assigned ABET Student Outcome and collectively cover its main meaning.

2. Measurability:
The PIs are directly measurable and use observable action verbs.

3. Non-overlap:
The PIs are distinct from each other and avoid redundancy.

4. Cross-course usability:
The PIs are general enough to be used across multiple courses and are not tied to one specific course, topic, or assignment.

5. Specificity, clarity, and single-skill focus:
The PIs avoid vague wording, are clear and accreditation-friendly, and each PI focuses on one main observable skill.

Total score:
Each PI set receives a maximum of 50 points.

Instructions:
- Evaluate each PI set independently.
- Base the evaluation only on the content of the PIs.
- Be strict but fair.
- Return valid JSON only.
- Do not include markdown.
- Do not include any text outside the JSON.

Required JSON format:
{{
  "evaluations": [
    {{
      "set_id": "Set A",
      "scores": {{
        "so_alignment_and_completeness": 0,
        "measurability": 0,
        "non_overlap": 0,
        "cross_course_usability": 0,
        "specificity_clarity_single_skill_focus": 0
      }},
      "total_score_out_of_50": 0,
      "brief_justification": "Short explanation."
    }}
  ]
}}

PI sets:
{pi_sets_text}
"""


def anonymize(pi_sets: dict, seed: int = 42):
    sources = list(pi_sets)
    random.Random(seed).shuffle(sources)
    anonymized = {f"Set {chr(65 + i)}": pi_sets[s] for i, s in enumerate(sources)}
    mapping = {f"Set {chr(65 + i)}": s for i, s in enumerate(sources)}
    return anonymized, mapping


def sets_for_judge(anonymized: dict, mapping: dict, exclude: str) -> str:
    blocks = [
        f"====================\n{set_id}\n====================\n{text.strip()}"
        for set_id, text in anonymized.items() if mapping[set_id] != exclude
    ]
    return "\n\n" + "\n\n".join(blocks)


def scores_by_set(all_results: dict) -> dict:
    table = {}
    for judge, result in all_results.items():
        for ev in result.get("evaluations", []):
            entry = table.setdefault(ev["set_id"], {"set_id": ev["set_id"], "evaluations": []})
            entry["evaluations"].append({
                "evaluator": judge,
                "scores": ev["scores"],
                "total_score_out_of_50": ev["total_score_out_of_50"],
                "brief_justification": ev["brief_justification"],
            })
    for entry in table.values():
        totals = [e["total_score_out_of_50"] for e in entry["evaluations"]]
        entry["mean_total_score_out_of_50"] = round(sum(totals) / len(totals), 2)
        entry["number_of_evaluators"] = len(totals)
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pi-dir", type=Path, default=Path("pi_sets"))
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    pi_sets = {src: (args.pi_dir / f).read_text(encoding="utf-8")
               for src, f in PI_SET_FILES.items()}
    anonymized, mapping = anonymize(pi_sets, seed=args.seed)
    save_json(args.out / "anonymized_pi_sets.json", anonymized)
    save_json(args.out / "set_mapping.json", mapping)

    all_results = {}
    for judge, (ask, exclude) in JUDGES.items():
        print(f"Scoring with {judge} (excluding its own set)")
        all_results[judge] = ask(evaluation_prompt(sets_for_judge(anonymized, mapping, exclude)))
    save_json(args.out / "all_model_evaluations.json", all_results)

    for set_id, entry in scores_by_set(all_results).items():
        save_json(args.out / "scores_by_set" / f"{set_id.replace(' ', '_')}_scores.json", entry)
    print(f"Results written to {args.out}")


if __name__ == "__main__":
    main()
