# Analysis, rubric v2

Made by `code/analysis_v2.py` (run from the repository root: `python code/analysis_v2.py`). Inputs:
`data/judge/final_score.csv`, `data/judge/judge_detail.csv`, `data/human/rescore/human_score_v2.xlsx`,
`data/human/rescore/rescore_packet.html` and `data/generations/`.

| File | Content | Report |
| --- | --- | --- |
| `rescore_key.csv` | R01–R10 → generation, rebuilt by matching the packet text to the generations; `similarity` / `runner_up` show each match is unambiguous | — |
| `judge_vs_human_items.csv` | every comparison, cell = human / judge | Table 6 |
| `reliability_v2.csv` | exact agreement, within 1, κw (linear) with 95% bootstrap CI, direction of disagreements | A4, Table 5 |
| `reliability_by_model_v2.csv` | agreement and direction per model | A4 |
| `disagreements_v2.csv` | each judge–human disagreement with the judge's rationale and evidence | A4 |
| `a1_scores.csv` | mean and counts of 0/1/2 per model and criterion | A1, Table 7 |
| `a1_all_criteria_met.csv` | conversations meeting all five criteria; how often each criterion is below 2 | A1 |
| `a2_model_comparison.csv` | Mann–Whitney U and Cliff's δ (positive = Claude higher) | A2, Table 7 |
| `a2_by_pattern.csv`, `a2_direction_by_pattern.csv` | mean per pattern and model; direction of the difference | A2, Table 8 |
| `a3_stability.csv` | runs matching the most common score of their problem | A3 |
| `c5_variation_by_model.csv` | judge's coding of how Example 2 varies | — |
| `items_below_2.csv` | the items behind the non-uniform scores | — |

## Main results

**Judge vs human (10 items, one human score per item; RQ3).** 33 of 40 scores agree. κw: C1 0.70, C2 0.84,
C4 0.80, C5 0.60. C1, C2 and C4 reach κw ≥ 0.61; C5 is just below (80% agreement). No disagreement is larger
than one point; the judge was higher in 3 and lower in 4. The CIs are wide (n = 10; C5 [0.00, 1.00]).

**Scores (RQ1, RQ2).**

| Criterion | Claude mean (0/1/2) | GPT mean (0/1/2) | δ | p |
| --- | --- | --- | --- | --- |
| C1 Integration | 1.93 (0/1/14) | 0.00 (15/0/0) | 1.00 | < .001 |
| C2 Subgoals | 1.60 (0/6/9) | 1.73 (2/0/13) | −0.21 | .21 |
| C3 Correctness | 2.00 | 2.00 | 0.00 | — |
| C4 Readability | 1.80 (0/3/12) | 1.00 (0/15/0) | 0.80 | < .001 |
| C5 Multiple examples | 2.00 (0/0/15) | 1.07 (0/14/1) | 0.93 | < .001 |

All five criteria met: Claude 9 of 15, GPT 0 of 15. Claude is higher in 15 of 20 pattern × criterion pairs,
equal in 4, lower in 1 (C2, summing). Scores are very stable across runs (14–15 of 15 per criterion).
