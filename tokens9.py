# -*- coding: utf-8 -*-
"""Fill «...» tokens in manuscript text from data/pubmed_counts9.json (unique PMIDs, first-year assignment).
«N:k» 2021-2025 count; «P:k» 2021-2025 share of all (%); «Y:k:yyyy» share in year (%); «C:k:yyyy» count in year;
«MIN:k»/«MAX:k» min/max yearly share 2021-2025; «FOLD», «GROW», «PREV5», «RATIO10», «DUP»;
«R:organ:p|d» share among the 11 organs of papers (p) or CELLxGENE human datasets (d)."""
import json, re
P = json.load(open("data/pubmed_counts9.json", encoding="utf-8"))
C = {k: {int(y): v for y, v in d.items()} for k, d in P["counts"].items()}
YR = range(2021, 2026)
N = lambda k: sum(C[k][y] for y in YR)
yp = lambda k, y: 100 * C[k][y] / C["all"][y]
NUMS = json.load(open("data/numbers9.json", encoding="utf-8"))["cxg"]["organ_datasets"]
ORG = {"brain": ("org_brain", "Brain / nervous system"), "blood": ("org_blood", "Blood / immune"), "breast": ("org_breast", "Breast"),
       "lung": ("org_lung", "Lung / airway"), "liver": ("org_liver", "Liver"), "gut": ("org_gut", "Gut"), "kidney": ("org_kidney", "Kidney / urinary"),
       "heart": ("org_heart", "Heart / vessel"), "pancreas": ("org_pancreas", "Pancreas"), "skin": ("org_skin", "Skin"), "eye": ("org_eye", "Eye")}
PS = sum(N(k) for k, _ in ORG.values()); DS = sum(NUMS[c] for _, c in ORG.values())
SHARE = {o: (100 * N(k) / PS, 100 * NUMS[c] / DS) for o, (k, c) in ORG.items()}
prev5 = sum(C["all"][y] for y in range(2016, 2021))
DUP_ALL = P["duplicates_removed"]["all"]

def f1(x): return f"{x:.1f}"
def val(tok):
    p = tok.split(":")
    if p[0] == "N": return f"{N(p[1]):,}"
    if p[0] == "P": return f1(100 * N(p[1]) / N("all"))
    if p[0] == "Y": return f1(yp(p[1], int(p[2])))
    if p[0] == "C": return f"{C[p[1]][int(p[2])]:,}"
    if p[0] == "MIN": return f1(min(yp(p[1], y) for y in YR))
    if p[0] == "MAX": return f1(max(yp(p[1], y) for y in YR))
    if p[0] == "R": return f1(SHARE[p[1]][0 if p[2] == "p" else 1])
    if tok == "FOLD": return f1(C["all"][2025] / C["all"][2021])
    if tok == "GROW": return f"{round(100 * (C['all'][2025] / C['all'][2024] - 1))}"
    if tok == "PREV5": return f"{prev5:,}"
    if tok == "RATIO10": return f1(N("all") / prev5)
    if tok == "DUP": return f"{DUP_ALL:,}"
    raise KeyError(tok)

def fill(text):
    out = re.sub(r"«([^»]+)»", lambda m: val(m.group(1)), text)
    assert "«" not in out and "»" not in out, out[:80]
    return out
