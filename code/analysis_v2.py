"""Result analysis for rubric v2 (report A1-A4).

Run from the repository root:  python code/analysis_v2.py
Needs pandas, numpy, scipy, openpyxl. Writes every table, one sheet each, to data/analysis/analysis_v2.xlsx.

Inputs
  data/judge/final_score.csv                  final scores (judge C1, C2, C4, C5 after R11; C3 from tests)
  data/judge/judge_detail.csv                 judge rationale and evidence per criterion
  data/human/rescore/human_score_v2.xlsx      blind human scores, R01-R10
  data/human/rescore/rescore_packet.html      the blind packet (used to map R01-R10 to generations)
  data/generations/*.jsonl                    the generations (same)

The repository has no rescore_KEY.csv, so the mapping R01-R10 -> generation is rebuilt by matching the text
of each packet section to the 30 main generations (word-set Jaccard). The script stops if any match is not
clearly ahead of the runner-up, and saves the mapping in the sheet rescore_key.
Each item was scored by one human rater (column `rater`); the judge is compared with that score.
"""
import html
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "analysis")
os.makedirs(OUT, exist_ok=True)

KEY = ["provider", "problem_id", "run"]
JUDGED = ["C1", "C2", "C4", "C5"]
ALL = ["C1", "C2", "C3", "C4", "C5"]
MODEL = {"anthropic": "Claude", "openai": "GPT"}
PATTERN = {"counting": "counting", "filterACollection": "filtering", "sum": "summing",
           "findBestInCollection": "finding the best", "linearSearching": "linear search"}
GENERATIONS = {"anthropic": "generations_followup_topic_anthropic_claude-sonnet-5-5.jsonl",
               "openai": "generations_followup_topic_openai_gpt-6-sol.jsonl"}
SEED, N_BOOT = 20261119, 10000          # report A4
CATS = np.array([0, 1, 2])


def path(*parts):
    return os.path.join(ROOT, *parts)


SHEETS = {}          # every table goes into one workbook: data/analysis/analysis_v2.xlsx


def save(df, name, index=False):
    """Keep a table for the workbook; `name` is its sheet name."""
    out = df.reset_index() if index else df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        out.columns = ["_".join(str(x) for x in col if str(x)) for col in out.columns]
    SHEETS[name] = out
    return df


# ---------------------------------------------------------------- loading
def read_xlsx_first_sheet(p):
    """Read the first sheet of an .xlsx into a DataFrame of strings (pandas.read_excel if openpyxl is there)."""
    try:
        return pd.read_excel(p, dtype=str).fillna("")
    except ImportError:
        pass
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    tag_t = "{%s}t" % ns["m"]
    with zipfile.ZipFile(p) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter(tag_t)))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter("{%s}row" % ns["m"]):
        cells = {}
        for c in row.findall("m:c", ns):
            col = re.match(r"[A-Z]+", c.get("r")).group()
            v = c.find("m:v", ns)
            if v is None:
                inline = c.find("m:is", ns)
                val = "".join(t.text or "" for t in inline.iter(tag_t)) if inline is not None else ""
            else:
                val = shared[int(v.text)] if c.get("t") == "s" else v.text
            cells[col] = val
        rows.append(cells)
    cols = sorted({k for r in rows for k in r}, key=lambda s: (len(s), s))
    table = [[r.get(c, "") for c in cols] for r in rows]
    return pd.DataFrame(table[1:], columns=[str(x).strip() for x in table[0]])


def load_generations():
    gens = []
    for provider, fname in GENERATIONS.items():
        with open(path("data", "generations", fname), encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                if str(r["run"]) == "pilot" or r.get("truncated"):
                    continue
                gens.append({"provider": provider, "problem_id": r["problem_id"], "run": str(r["run"]),
                             "text": r["output_1"] + "\n" + r["output_2"],
                             "tokens_1": (r.get("usage") or {}).get("output_tokens_1"),
                             "record": r})
    return gens


def words(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return set(re.findall(r"[A-Za-z_][A-Za-z_0-9]{2,}", text))


def rebuild_key(gens):
    """Map R01-R10 in the blind packet to generations by text overlap."""
    with open(path("data", "human", "rescore", "rescore_packet.html"), encoding="utf-8") as f:
        packet = f.read()
    parts = re.split(r"<h2 class='id'>(R\d\d)</h2>", packet)
    sections = {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}
    gen_words = [(g, words(g["text"])) for g in gens]
    rows = []
    for rid, sec in sorted(sections.items()):
        w = words(sec)
        scored = sorted(((len(w & gw) / len(w | gw), g) for g, gw in gen_words), key=lambda x: -x[0])
        (best, g), (second, _) = scored[0], scored[1]
        if best - second < 0.04 or best < 0.45:
            raise RuntimeError(f"{rid}: no clear match ({best:.2f} vs {second:.2f}); add rescore_KEY.csv by hand")
        rows.append({"rescore_id": rid, **{k: g[k] for k in KEY},
                     "similarity": round(best, 2), "runner_up": round(second, 2)})
    key = pd.DataFrame(rows)
    if key[KEY].duplicated().any():
        raise RuntimeError("two packet items matched the same generation")
    return key


final = pd.read_csv(path("data", "judge", "final_score.csv"), dtype={"run": str})
final["model"] = final["provider"].map(MODEL)
final["pattern"] = final["problem_id"].map(PATTERN)
detail = pd.read_csv(path("data", "judge", "judge_detail.csv"), dtype={"run": str})
assert len(final) == 30, f"expected 30 final scores, got {len(final)}"

gens = load_generations()
key = save(rebuild_key(gens), "rescore_key")

human = read_xlsx_first_sheet(path("data", "human", "rescore", "human_score_v2.xlsx"))
human.columns = [c.strip() for c in human.columns]
human["rescore_id"] = human["rescore_id"].str.strip()
for c in JUDGED:
    human[c] = human[c].astype(str).str.strip().astype(float).astype(int)
human = human.merge(key[["rescore_id"] + KEY], on="rescore_id", how="left")
assert human[KEY].notna().all().all() and len(human) == 10

# ---------------------------------------------------------------- A4: judge vs human
def weighted_kappa(a, b):
    """Cohen's weighted kappa, linear weights, categories 0-2 (same as gemini_judge_v2.ipynb)."""
    obs = np.zeros((3, 3))
    for x, y in zip(a, b):
        obs[x, y] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(1), obs.sum(0))
    w = np.abs(np.subtract.outer(CATS, CATS)) / 2
    denom = (w * exp).sum()
    return np.nan if denom == 0 else 1 - (w * obs).sum() / denom


def bootstrap_ci(a, b):
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(a), len(a))
        v = weighted_kappa(a[idx], b[idx])
        if not np.isnan(v):
            vals.append(v)
    if len(vals) < N_BOOT / 2:
        return np.nan, np.nan
    return tuple(np.percentile(vals, [2.5, 97.5]))


pairs = human.merge(final[KEY + ["model", "pattern"] + JUDGED], on=KEY, suffixes=("_human", "_judge"))
pairs = pairs.sort_values("rescore_id").reset_index(drop=True)

item_rows = []
for r in pairs.to_dict("records"):
    row = {"rescore_id": r["rescore_id"], "rater": r.get("rater", ""), "model": r["model"],
           "pattern": r["pattern"], "run": r["run"]}
    for c in JUDGED:
        row[c] = f"{r[c + '_human']} / {r[c + '_judge']}"
    item_rows.append(row)
save(pd.DataFrame(item_rows), "A4_judge_vs_human")

rel_rows = []
for c in JUDGED:
    h, j = pairs[c + "_human"].values, pairs[c + "_judge"].values
    lo, hi = bootstrap_ci(h, j)
    rel_rows.append({"criterion": c, "n": len(h), "agreement_%": round(100 * np.mean(h == j)),
                     "within_1_%": round(100 * np.mean(np.abs(h - j) <= 1)),
                     "kappa_w": round(weighted_kappa(h, j), 2), "ci_low": round(lo, 2), "ci_high": round(hi, 2),
                     "judge_higher": int((j > h).sum()), "judge_lower": int((j < h).sum()),
                     "two_point": int((np.abs(j - h) == 2).sum()),
                     "adequate (kappa_w >= 0.61)": bool(weighted_kappa(h, j) >= 0.61)})
reliability = save(pd.DataFrame(rel_rows), "A4_reliability")

# per model: where do the disagreements sit
by_model = []
for m, g in pairs.groupby("model"):
    for c in JUDGED:
        h, j = g[c + "_human"].values, g[c + "_judge"].values
        by_model.append({"model": m, "criterion": c, "n": len(g), "agree": int((h == j).sum()),
                         "judge_higher": int((j > h).sum()), "judge_lower": int((j < h).sum()),
                         "human_mean": round(h.mean(), 2), "judge_mean": round(j.mean(), 2)})
save(pd.DataFrame(by_model), "A4_by_model")

dis = []
det = detail.set_index(KEY + ["criterion"])
for r in pairs.to_dict("records"):
    for c in JUDGED:
        if r[c + "_human"] != r[c + "_judge"]:
            d = det.loc[(r["provider"], r["problem_id"], r["run"], c)]
            dis.append({"rescore_id": r["rescore_id"], "rater": r.get("rater", ""), "model": r["model"],
                        "pattern": r["pattern"], "run": r["run"], "criterion": c,
                        "human": r[c + "_human"], "judge": r[c + "_judge"],
                        "judge_rationale": d["rationale"], "judge_evidence": d["evidence"]})
disagreements = save(pd.DataFrame(dis), "A4_disagreements")

# ---------------------------------------------------------------- A1-A3: final scores
a1 = []
for m, g in final.groupby("model"):
    for c in ALL:
        n = g[c].value_counts().reindex([0, 1, 2], fill_value=0)
        a1.append({"model": m, "criterion": c, "mean": round(g[c].mean(), 2),
                   "n0": int(n[0]), "n1": int(n[1]), "n2": int(n[2])})
A1 = save(pd.DataFrame(a1), "A1_scores")

all_met = final[(final[ALL] == 2).all(axis=1)].groupby("model").size().reindex(MODEL.values(), fill_value=0)
met_rows = [{"model": m, "all_five_met": int(all_met[m]), "out_of": int((final["model"] == m).sum())}
            for m in MODEL.values()]
# which single criterion most often blocks "all met"
for row in met_rows:
    g = final[final["model"] == row["model"]]
    for c in ALL:
        row[f"below_2_{c}"] = int((g[c] < 2).sum())
save(pd.DataFrame(met_rows), "A1_all_criteria_met")


def cliffs_delta(x, y):
    x, y = np.asarray(x), np.asarray(y)
    return float(np.mean(np.sign(x[:, None] - y[None, :])))


a2 = []
for c in ALL:
    x = final.loc[final["model"] == "Claude", c].values
    y = final.loc[final["model"] == "GPT", c].values
    if np.all(x == x[0]) and np.all(y == x[0]):
        p = np.nan                       # identical constant scores: no test
    else:
        p = mannwhitneyu(x, y, alternative="two-sided").pvalue
    a2.append({"criterion": c, "Claude_mean": round(x.mean(), 2), "GPT_mean": round(y.mean(), 2),
               "cliffs_delta": round(cliffs_delta(x, y), 2), "mann_whitney_p": p})
A2 = save(pd.DataFrame(a2), "A2_model_comparison")

by_pattern = final.pivot_table(index="pattern", columns="model", values=JUDGED, aggfunc="mean").round(2)
by_pattern = by_pattern.reindex(list(PATTERN.values()))
save(by_pattern, "A2_by_pattern", index=True)
direction = {"Claude higher": 0, "GPT higher": 0, "equal": 0}
dir_rows = []
for c in JUDGED:
    for p in by_pattern.index:
        cl, gp = by_pattern.loc[p, (c, "Claude")], by_pattern.loc[p, (c, "GPT")]
        d = "Claude higher" if cl > gp else "GPT higher" if gp > cl else "equal"
        direction[d] += 1
        dir_rows.append({"criterion": c, "pattern": p, "Claude": cl, "GPT": gp, "direction": d})
save(pd.DataFrame(dir_rows), "A2_direction")

a3 = []
for m, g in final.groupby("model"):
    row = {"model": m}
    for c in ALL:
        row[c] = int(sum(gg[c].value_counts().iloc[0] for _, gg in g.groupby("problem_id")))
    row["out_of"] = len(g)
    a3.append(row)
A3 = save(pd.DataFrame(a3), "A3_stability")

variation = final.groupby(["model", "judge_c5_variation"]).size().unstack(fill_value=0)
save(variation, "C5_variation", index=True)

# GPT C2 = 0 cases and Claude C1 = 1 cases: the items behind the few non-uniform scores
odd = final[((final.model == "GPT") & (final.C2 < 2)) | ((final.model == "Claude") & (final[JUDGED] < 2).any(axis=1))]
save(odd[KEY + ["model"] + ALL + ["ex2_status", "judge_c5_variation"]], "items_below_2")

# ---------------------------------------------------------------- printout
pd.set_option("display.width", 200)
print("Rescore key (rebuilt from the packet):\n", key.to_string(index=False), "\n")
print("A4 judge vs human (human / judge):\n", pd.DataFrame(item_rows).to_string(index=False), "\n")
print(reliability.to_string(index=False), "\n")
print(pd.DataFrame(by_model).to_string(index=False), "\n")
print(f"Disagreements: {len(disagreements)} of {len(pairs) * len(JUDGED)}\n")
print("A1:\n", A1.pivot(index="criterion", columns="model", values=["mean", "n0", "n1", "n2"]), "\n")
print(pd.DataFrame(met_rows).to_string(index=False), "\n")
print("A2:\n", A2.to_string(index=False), "\n")
print(by_pattern, "\n", direction, "\n")
print("A3:\n", A3.to_string(index=False), "\n")
print(variation, "\n")
print(odd[KEY + ALL].to_string(index=False))
workbook = os.path.join(OUT, "analysis_v2.xlsx")
with pd.ExcelWriter(workbook) as xw:          # needs openpyxl
    for name, df in SHEETS.items():
        df.to_excel(xw, sheet_name=name, index=False)
print("\nSaved", len(SHEETS), "sheets to", workbook)
