# Do LLMs Give Good Worked Examples by Default?

Yijun Dong and Zishuo Xu, December 2026

We asked two LLMs (Claude Sonnet 5.5 and GPT-6 Sol) for two worked examples of five introductory programming
patterns, without telling them what a good worked example looks like, and scored the answers with a rubric
built from the worked-example literature. Correctness is tested automatically; the other criteria are scored by
an LLM judge (Gemini 3.8 Flash) that we validated against two human raters.

## Repository contents

```
├── README.md
├── LICENSE                          MIT (code)
├── rubric/rubric.md                 the rubric: criteria, anchors, rules and their sources
├── prompts/prompts.json             the five problems and the two prompts
├── code/
│   ├── worked_examples_experiment.ipynb   generation (Claude / GPT) + automated checks (C3, Example 2)
│   └── gemini_judge_v2.ipynb           LLM judge, validation against the raters, final scores, analysis
├── data/
│   ├── generations/                 one JSONL record per conversation, per generator
│   ├── checks/                      automated test results; extracted Example 1 code
│   ├── human/                       rating materials and the raters' scores (rescore/)
│   └── judge/                       judge records, final scores, agreement and analysis (rubric v2)
└── archive/rubric_v1/               first-round results with the earlier rubric (not the final results)
```

## Design in brief

| | |
|---|---|
| Problems | counting, filterACollection, sum, findBestInCollection, linearSearching (programming plans from Demirtaş et al., 2024) |
| Prompts | Turn 1: "Create a worked example in Python for a novice programmer…" + the problem. Turn 2: "Give me another worked example of {topic}." No rubric criterion is mentioned. |
| Generations | 5 problems × 2 models × 3 runs = 30 conversations (plus 10 pilot conversations, excluded) |
| Scoring | C3 by automated tests on all 30; C1, C2, C4, C5 by the Gemini judge on all 30 and by two blinded raters on a random 10 |
| Agreement | exact agreement and linearly weighted κ with a 95% bootstrap CI (10,000 resamples, seed 20261119) |

The rubric has five criteria scored 0–2: C1 Integration, C2 Subgoals, C3 Correctness, C4 Readability and C5
Multiple examples. Every anchor and rule cites Atkinson et al. (2000), Jury et al. (2024) or Demirtaş et al.
(2024), or is marked as a definition we wrote from them. See [rubric/rubric.md](rubric/rubric.md).

## Reproducing the results

### Judge, validation and analysis

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dyj20250605/llm-worked-examples-eval/blob/main/code/gemini_judge_v2.ipynb)

1. Open `code/gemini_judge_v2.ipynb` in Colab with the badge above.
2. In section 1, set `RUN_FROM = "repo"`. The notebook clones this repository and reads the data from it.
3. Run all cells. Outputs are written to `/content/outputs`.

Without an API key (`FRESH_JUDGE_RUN = False`), the notebook reuses the saved judge outputs in `data/judge/` and
reproduces the agreement tables, final scores and analysis from them. This checks the computation, not the judge:
it does not ask Gemini again. If no saved judge outputs are in the repository yet, the notebook calls Gemini instead.

To re-run the judge itself, set `FRESH_JUDGE_RUN = True`, add your own `GEMINI_API_KEY` in Colab Secrets
(key icon on the left, with notebook access turned on) and run all cells. The scores may differ somewhat from
ours, because LLM output is non-deterministic. The free tier allows about 20 requests
per day, so the 30 calls take two days; finished calls are skipped when you run again.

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
- `data/human/rescore/`: the round-2 blinded packet (the same 10 items as round 1, renumbered R01–R10 in a new random order, model hidden), each rater's sheet (raters A and B)
  and, after discussion, the consensus. `rescore_KEY.csv` maps R01–R10 to the generations.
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
