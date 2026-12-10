# -*- coding: utf-8 -*-
"""v9: PubMed 건수를 고유 PMID 기준으로 다시 센다.
연도별 pdat 질의는 전자출판·인쇄 연도가 다른 논문을 두 해에 중복으로 잡으므로,
각 PMID를 core 질의에서 처음 나온 연도 하나에 배정하고 하위 묶음도 같은 배정을 쓴다."""
import json, time, urllib.parse, urllib.request, sys, importlib.util
spec = importlib.util.spec_from_file_location("c", "counts.py")
src = open("counts.py", encoding="utf-8").read().split("def count(")[0]
ns = {}; exec(src, ns)
CORE, SUB = ns["CORE"], ns["SUB"]
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
def ids(term, y):
    q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 9999,
                                "datetype": "pdat", "mindate": f"{y}/01/01", "maxdate": f"{y}/12/31"})
    for a in range(6):
        try:
            req = urllib.request.Request(BASE + "?" + q, headers={"User-Agent": "python-urllib"})
            r = json.load(urllib.request.urlopen(req, timeout=90))["esearchresult"]
            assert int(r["count"]) == len(r["idlist"]), "retmax"
            return r["idlist"]
        except Exception as e:
            time.sleep(3 + 3 * a)
    raise RuntimeError(term)
YEARS = range(2016, 2026)
raw = {}
for k, s in SUB.items():
    term = CORE if not s else f"{CORE} AND {s}"
    raw[k] = {y: ids(term, y) for y in YEARS if not time.sleep(0.35)}
    print(k, {y: len(v) for y, v in raw[k].items()}, flush=True)
first = {}
for y in YEARS:
    for p in raw["all"][y]:
        first.setdefault(p, y)
counts, dup = {}, {}
for k in SUB:
    allp = set().union(*raw[k].values())
    counts[k] = {y: sum(1 for p in allp if first.get(p) == y) for y in YEARS}
    dup[k] = sum(len(v) for v in raw[k].values()) - len(allp)
    assert all(p in first for p in allp), k
json.dump({"core": CORE, "sub": SUB, "counts": counts, "raw_counts": {k: {y: len(v) for y, v in raw[k].items()} for k in raw},
           "duplicates_removed": dup, "rule": "unique PMID, assigned to first pdat year in core query",
           "retrieved": time.strftime("%Y-%m-%d")},
          open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({k: sorted(set().union(*raw[k].values())) for k in raw}, open(sys.argv[2], "w"))
print("done")
