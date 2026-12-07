# Do LLMs Give Good Worked Examples by Default?

Yijun Dong and Zishuo Xu, December 2026

We asked two LLMs (Claude Sonnet 5.5 and GPT-6 Sol) for two worked examples of five introductory programming
patterns, without telling them what a good worked example looks like, and scored the answers with a rubric
built from the worked-example literature. Correctness is tested automatically; the other criteria are scored by
an LLM judge (Gemini 3.8 Flash) that we validated against blinded human scores on 10 conversations.

## Repository contents

```
├── README.md
├── LICENSE                          MIT (code)
├── rubric/rubric.md                 the rubric: criteria, anchors, rules and their sources
├── prompts/prompts.json             the five problems and the two prompts
├── code/
│   ├── worked_examples_experiment.ipynb   generation (Claude / GPT) + automated checks (C3, Example 2)
│   ├── gemini_judge_v2.ipynb           LLM judge (rubric v2) and final scores
│   └── analysis_v2.py                  judge validation against the human scores, and the result analysis
├── data/
│   ├── generations/                 one JSONL record per conversation, per generator
│   ├── checks/                      automated test results; extracted Example 1 code
│   ├── human/                       blinded rating packet and the human scores (rescore/)
│   ├── judge/                       final scores and the judge's rationale and evidence (rubric v2)
│   └── analysis/                    all result tables (analysis_v2.xlsx) and a guide to them
└── archive/rubric_v1/               first-round results with the earlier rubric (not the final results)
```

## Design in brief

| | |
|---|---|
| Problems | counting, filterACollection, sum, findBestInCollection, linearSearching (programming plans from Demirtaş et al., 2024) |
| Prompts | Turn 1: "Create a worked example in Python for a novice programmer…" + the problem. Turn 2: "Give me another worked example of {topic}." No rubric criterion is mentioned. |
| Generations | 5 problems × 2 models × 3 runs = 30 conversations (plus 10 pilot conversations, excluded) |
| Scoring | C3 by automated tests on all 30; C1, C2, C4, C5 by the Gemini judge on all 30; a random 10 also by a blinded human rater (two raters, five items each) |
| Agreement | exact agreement and linearly weighted κ with a 95% bootstrap CI (10,000 resamples, seed 20261119) |

The rubric has five criteria scored 0–2: C1 Integration, C2 Subgoals, C3 Correctness, C4 Readability and C5
Multiple examples. Every anchor and rule cites Atkinson et al. (2000), Jury et al. (2024) or Demirtaş et al.
(2024), or is marked as a definition we wrote from them. See [rubric/rubric.md](rubric/rubric.md).

## Reproducing the results

### Validation and analysis (no API key needed)

From the repository root, with Python 3 and `pandas`, `numpy`, `scipy` and `openpyxl`:

```
python code/analysis_v2.py
```

The script reads the saved final scores and judge rationales (`data/judge/`), the human scores and the blinded
packet (`data/human/rescore/`) and the generations, and writes every table to `data/analysis/analysis_v2.xlsx`:
judge–human agreement (A4), scores and model comparison (A1, A2) and run-to-run stability (A3).
[data/analysis/README.md](data/analysis/README.md) lists the sheets. This checks the computation, not the
judge: it does not ask Gemini again.

### Judge

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dyj20250605/llm-worked-examples-eval/blob/main/code/gemini_judge_v2.ipynb)

`code/gemini_judge_v2.ipynb` holds the judge prompt (rubric v2) and produces the final scores. To re-run the
judge, open it in Colab with the badge above, set `RUN_FROM = "repo"` and `FRESH_JUDGE_RUN = True` in section 1,
add your own `GEMINI_API_KEY` in Colab Secrets (key icon on the left, with notebook access turned on) and run all
cells. Outputs are written to `/content/outputs`. The scores may differ somewhat from ours, because LLM output
is non-deterministic. The free tier allows about 20 requests per day, so the 30 calls take two days; finished
calls are skipped when you run again.

### Generations

`code/worked_examples_experiment.ipynb` generates the conversations and runs the automated checks. Open it in
Colab, copy `prompts/prompts.json` into a folder in your own Google Drive, set `DATA_DIR` to that folder and
`PROVIDER`/`MODEL` at the top, and add your own `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` in Colab Secrets. New
generations will differ from ours, because the models are non-deterministic and change over time.

## Data notes

- `data/generations/*.jsonl`: both prompts, both outputs, the model ID returned by the API, token usage, stop
  reason and date for each conversation.
- `data/checks/*.csv`: C3 test results and the status of Example 2 (`ok`, `review`, `incorrect`). Three
  `incorrect` flags were checker false alarms, checked by hand; the judge notebook lists them in `C5_CAP_EXEMPT`.
- `data/human/rescore/`: the round-2 blinded packet (`rescore_packet.html`: the same 10 items as round 1,
  renumbered R01–R10 in a new random order, model hidden) and the human scores (`human_score_v2.xlsx`; R01–R05
  scored by one rater, R06–R10 by the other). The mapping from R01–R10 to the generations is in the sheet
  `rescore_key` of `data/analysis/analysis_v2.xlsx`; the analysis script rebuilds it from the packet text.
- `data/judge/`: `final_score.csv` holds the final scores of all 30 conversations (judge for C1, C2, C4 and C5,
  with C5 set by the Example 2 check where it applies; automated tests for C3). `judge_detail.csv` holds the
  judge's evidence and rationale for every score.
- `data/analysis/`: `analysis_v2.xlsx`, all result tables, one sheet each, made by `code/analysis_v2.py`.
- `archive/rubric_v1/`: the first round, scored with an earlier version of the rubric. The rubric was revised
  after that round to tie every rule to a source, and the 10 items were re-scored blind. These files are kept for
  transparency; the results in the report use rubric v2.

## License

Code: MIT (see `LICENSE`). Data and rubric: CC BY 4.0. The generated examples are outputs of commercial models
and are shared for research.

## References

- Atkinson, R. K., Derry, S. J., Renkl, A., & Wortham, D. (2000). Learning from examples: Instructional principles
  from the worked examples research. *Review of Educational Research*, 70(2), 181–214.
- Demirtaş, M. A., Fowler, M., Hu, N., & Cunningham, K. (2024). Validating, refining, and identifying programming
  plans using learning curve analysis on code writing data. *ICER '24*. https://doi.org/10.1145/3632620.3671120
- Jury, B., Lorusso, A., Leinonen, J., Denny, P., & Luxton-Reilly, A. (2024). Evaluating LLM-generated worked
  examples in an introductory programming course. *ACE '24*, 77–86. https://doi.org/10.1145/3636243.3636252
