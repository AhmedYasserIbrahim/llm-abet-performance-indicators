"""Generate a Performance Indicator (PI) set for the seven ABET Student
Outcomes with ChatGPT, Claude and Gemini, using the same structured prompt.

Usage:
    python src/generate_pis.py --out pi_sets/
"""

import argparse
from pathlib import Path

from common import ABET_STUDENT_OUTCOMES, ask_claude, ask_gemini, ask_openai

PI_GENERATION_PROMPT = f"""
Act as an ABET assessment specialist. For each of the 7 ABET Student Outcomes (SO1–SO7), produce 2 to 4 Performance Indicators (PIs) that are specific, directly measurable, non-overlapping, and usable across multiple courses.
ABET Student Outcomes:
{ABET_STUDENT_OUTCOMES}

For each SO:
1. Briefly restate the outcome in one sentence.
2. List 2 to 4 PIs using one observable action verb per PI.
3. After each PI, add one sentence explaining why it is distinct from the other PIs for that SO and how it can be measured.
4. Avoid vague, redundant, course-specific, or multi-skill wording.

Then include a final review table with columns:
SO | PI | Measurable? | Non-overlapping? | Cross-course usable? | Revision needed?

Revise any weak PI before finalizing so the final set is clean and assessment-ready.

Use concise, accreditation-friendly language and no extra commentary.
"""

GENERATORS = {
    "chatgpt": ask_openai,
    "claude": ask_claude,
    "gemini": lambda prompt: ask_gemini(prompt, temperature=0.2),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("pi_sets"))
    parser.add_argument("--models", nargs="+", default=list(GENERATORS),
                        choices=list(GENERATORS))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.models:
        path = args.out / f"{name}.txt"
        path.write_text(GENERATORS[name](PI_GENERATION_PROMPT), encoding="utf-8")
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
