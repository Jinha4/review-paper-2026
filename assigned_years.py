# -*- coding: utf-8 -*-
"""Write data/pubmed_assigned_year.json: every PMID of the core query (2016-2025) with the first
publication year in which a per-year PubMed search returned it (the rule used in counts9.py),
and check the per-year totals against data/pubmed_counts9.json."""
import json, time
import types
c = types.SimpleNamespace()
exec(open("counts9.py", encoding="utf-8").read().split("YEARS = range(")[0], c.__dict__)

first = {}
for y in range(2016, 2026):
    for p in c.ids(c.CORE, y):
        first.setdefault(p, y)
    time.sleep(0.35)
per_year = {y: sum(1 for v in first.values() if v == y) for y in range(2016, 2026)}
ref = {int(y): v for y, v in json.load(open("data/pubmed_counts9.json", encoding="utf-8"))["counts"]["all"].items()}
json.dump({"rule": "each PMID assigned to the first year (2016-2025) in which the core query returned it",
           "retrieved": time.strftime("%Y-%m-%d"), "per_year": per_year, "pmid_year": dict(sorted(first.items()))},
          open("data/pubmed_assigned_year.json", "w", encoding="utf-8"), indent=0)
print("per_year", per_year)
print("matches pubmed_counts9.json:", per_year == ref, ref)
