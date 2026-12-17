# LLM-generated Performance Indicators for ABET Student Outcomes

Code, prompts, PI sets and blind evaluation results for the paper **"Using AI to Generate Performance Indicators for the Assessment of Student Outcomes in Engineering Education"** (Yasser Ibrahim Mansour, Mahmoud Nawar, Ahmed Ibrahim), presented at the 29th International Conference on Interactive Collaborative Learning (ICL 2026), Cologne, Germany.

ABET requires engineering programs to assess seven Student Outcomes (SOs), but leaves the Performance Indicators (PIs) used to measure them to each program. Writing PIs that are measurable, non-overlapping and reusable across courses is slow and hard to do consistently. This study tests whether a structured prompt lets general-purpose LLMs produce better PI sets than an institutional draft, and evaluates the sets blind.

## Study design

1. **Prompt.** One structured prompt asks for 2–4 PIs per Student Outcome, each with one observable action verb, a sentence on how it differs from the other PIs and how it is measured, and a self-review table. See [`src/generate_pis.py`](src/generate_pis.py).
2. **Generation.** The same prompt was sent to ChatGPT (`gpt-5.5`), Claude (`claude-opus-4-7`) and Gemini (`gemini-2.5-pro`).
3. **Reference set.** A draft PI set written by the Quality Assurance unit of the Civil and Environmental Engineering (CEE) program at Prince Sultan University.
4. **Anonymisation.** The four sets were shuffled with a fixed seed and relabelled Set A to Set D. Source names never appear in an evaluation prompt.
5. **Blind cross-evaluation.** Each LLM scored every set except its own, on five criteria scored 1–10 (maximum 50):
   - SO alignment and completeness
   - measurability
   - non-overlap
   - cross-course usability
   - specificity, clarity and single-skill focus

   The rubric tells judges to ignore formatting. The CEE set was scored by all three judges and each LLM set by two.

## Results

| Rank | PI set | Mean score /50 | Alignment | Measurability | Non-overlap | Cross-course | Specificity |
|---|---|---|---|---|---|---|---|
| 1 | Claude (Set B) | **48.5** | 10.0 | 9.5 | 9.5 | 10.0 | 9.5 |
| 2 | ChatGPT (Set D) | 48.0 | 9.5 | 9.5 | 10.0 | 9.5 | 9.5 |
| 3 | Gemini (Set A) | 44.0 | 8.5 | 9.0 | 9.0 | 9.0 | 8.5 |
| 4 | CEE reference (Set C) | 28.0 | 5.3 | 5.0 | 5.0 | 8.0 | 4.7 |

Criterion columns are means across judges. Produced by [`src/summarize_results.py`](src/summarize_results.py) from the files in [`results/`](results).

The two top sets split each outcome into distinct, observable, single-skill indicators instead of restating the ABET wording. Claude's set was the most complete: it covered audience adaptation in SO3, leadership in SO5, experimentation in SO6, and added a verification PI to SO1 and a final-design PI to SO2. The CEE reference set scored well on cross-course usability but low on measurability and non-overlap, because several of its PIs repeat the outcome text or combine more than one skill.

Example, SO1 (identify, formulate and solve complex engineering problems):

| Source | PIs |
|---|---|
| CEE reference | Identify the problem · Formulate the problem by applying principles of engineering, science and mathematics · Solve the problem by applying the same principles |
| Claude | Identify key variables, constraints and assumptions · Formulate mathematical or engineering models · Apply appropriate principles to obtain a valid solution · Verify the reasonableness of solutions |

The paper concludes that LLMs work well as co-creation partners for assessment design under faculty review, and recommends keeping expert validation in the loop before adoption.

## Repository structure

```
src/
  common.py              ABET Student Outcomes, model names, API clients
  generate_pis.py        generates one PI set per model from the shared prompt
  evaluate_pis.py        anonymises the sets and runs the blind cross-evaluation
  summarize_results.py   ranking table and per-criterion means
pi_sets/
  chatgpt.txt  claude.txt  gemini.txt  cee_reference.txt
results/
  anonymized_pi_sets.json   the four sets as the judges saw them
  set_mapping.json          Set A-D to source ("Experts" is the CEE reference set)
  all_model_evaluations.json raw judge outputs with justifications
  scores_by_set/            scores grouped by set
  summary.csv               output of summarize_results.py
```

## Running it

```bash
pip install -r requirements.txt
cp .env.example .env          # add OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY
export $(cat .env | xargs)

python src/generate_pis.py --out pi_sets/       # overwrites the LLM sets in pi_sets/
python src/evaluate_pis.py --pi-dir pi_sets/ --out results/
python src/summarize_results.py --results results/
```

`summarize_results.py` needs no API keys and reproduces the table above from the saved results.

## Limitations

- LLM judges are not a substitute for human raters. Each LLM set was scored by two judges and the CEE set by three, so the CEE mean has a different judge composition.
- Each set was generated and scored once. Model outputs vary between runs and model versions.
- The rubric was not validated for inter-rater reliability.

## Related work

The accreditation assessment tool from earlier work in this project is at [AhmedYasserIbrahim/accredicheck](https://github.com/AhmedYasserIbrahim/accredicheck).

## Data

The CEE reference PI set was written by the Quality Assurance unit of the Civil and Environmental Engineering program at Prince Sultan University and is included for reproducibility.
