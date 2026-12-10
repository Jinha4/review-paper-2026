# review paper 2026

Data and scripts behind the counts and Figures 2-4 of the review
"Deep learning for RNA sequencing-based bioinformatics: methods, research trends and verification of results over the past five years".

## Contents

| Path | What it is |
|---|---|
| `counts.py` | PubMed search terms: the core query (deep learning terms AND RNA-seq/transcriptome terms, reviews excluded) and the subgroup terms for data type, architecture, organ, disease, species and verification (Supplementary Table S1). |
| `counts9.py` | Runs the per-year PubMed searches (E-utilities `esearch`, title/abstract fields, publication years 2016-2025), assigns each PMID to the first year in which it was returned, and counts the core query and every subgroup on these unique records. |
| `assigned_years.py` | Writes the PMID-to-year assignment of the core query and checks the per-year totals against `data/pubmed_counts9.json`. |
| `figs9.py` | Produces Figures 1-4 (English and Korean labels) and `data/numbers9.json` from the two data files below. |
| `tokens9.py` | Computes the numbers quoted in the manuscript text from `data/pubmed_counts9.json` and `data/numbers9.json`. |
| `data/pubmed_counts9.json` | Unique-record counts per year for the core query and each subgroup, with the exact query strings. |
| `data/pubmed_ids9.json` | PMIDs returned for the core query and for each subgroup (2016-2025). |
| `data/pubmed_assigned_year.json` | Each core-query PMID with its assigned publication year. |
| `data/cellxgene_datasets.json` | Metadata of all 2,302 public datasets in CZ CELLxGENE Discover, retrieved on 5 December 2026 from the public curation API (`https://api.cellxgene.cziscience.com/curation/v1/datasets`). |
| `data/numbers9.json` | Summaries derived from the two sources (organ, species, disease and ancestry counts; values plotted in Figure 3). |
| `figures/` | Figures 2-4 as PNG and PDF. |

## Search dates

- PubMed: 10 December 2026. PubMed records change over time, so a new search will give slightly different counts.
- CZ CELLxGENE Discover: 5 December 2026.

## Counting rule

A per-year PubMed search by publication date returns a record in both years when its electronic and print dates fall in different years. Each PMID is therefore counted once and assigned to the first year (2016-2025) in which the core query returned it. Subgroups are counted on the same assignment. Counts are keyword matches in titles and abstracts; no record was screened by hand.

## Reproducing

Python 3 with `matplotlib`; no other packages. Run from this folder:

```
python counts9.py data/pubmed_counts9.json data/pubmed_ids9.json
python assigned_years.py
mkdir fig9
python figs9.py
```

`counts9.py` and `assigned_years.py` query PubMed and overwrite the files in `data/`.
