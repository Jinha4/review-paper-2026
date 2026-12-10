# -*- coding: utf-8 -*-
"""v9: Figure 1-4 생성(고유 PMID 집계, 새 Figure 3) (영문/한글 라벨). 수치는 data/pubmed_counts9.json, data/cellxgene_datasets.json에서만 읽는다."""
import json, collections, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

P = json.load(open("data/pubmed_counts9.json", encoding="utf-8"))["counts"]
P = {k: {int(y): v for y, v in d.items()} for k, d in P.items()}
YR = [2021, 2022, 2023, 2024, 2025]
S5 = lambda k: sum(P[k][y] for y in YR)
C = {"ink": "#222222", "grey": "#9a9a9a", "light": "#d9d9d9", "blue": "#2f5d8a", "teal": "#3b8f8a",
     "orange": "#c9722e", "red": "#a63d40", "purple": "#6b5b95", "olive": "#7a8b3a", "brown": "#8a6d4b"}

# ---------- CELLxGENE ----------
D = json.load(open("data/cellxgene_datasets.json", encoding="utf-8"))
H = [x for x in D if any(o["label"] == "Homo sapiens" for o in x["organism"])]
MAP = [("Brain / nervous system", ["brain","cortex","cerebr","gyrus","hippocamp","nucle","thalam","brodmann","frontal lobe","temporal lobe","parietal lobe","occipital lobe","limbic lobe","amygdal","striatum","putamen","cerebell","pons","pontine","medulla oblong","midbrain","spinal cord","substantia","ganglion","pallidus","claustrum","neural","forebrain","telencephal","diencephal","metencephal","white matter","caudate","insula","colliculus","dorsal root","geniculate","mammillary","pretectal","subicul","ca1","ca2","ca3","ca4","retrosplenial","olivary","tuberal","tegment","reticular formation","meninx","dentate","entorhinal","periaqueductal","locus","raphe","habenula","zona incerta","septum pellucid","operculum","precuneus","cuneus","myelencephal","hindbrain","arcuate","preoptic","central nervous","sulcus","ventricle","olfactory bulb"]),
 ("Blood / immune", ["blood","bone marrow","lymph node","spleen","thymus","tonsil","lymph"]),
 ("Lung / airway", ["lung","bronch","trachea","nasal","nose","airway","alveol","respiratory","pleura","nasopharynx","olfactory epithel","olfactory segment"]),
 ("Heart / vessel", ["heart","cardiac","left ventricle","right ventricle","atrium","aorta","artery","vein","vasculature","coronary","interventricular","myocard","pericard","vessel","sinoatrial","atrioventricular","apex of"]),
 ("Gut", ["colon","intestin","ileum","ileal","jejun","duoden","rectum","rectosigmoid","caecum","cecum","appendix","esophag","stomach","gastric","pylor","mesenter","peritoneum","omentum","lamina propria","enteric"]),
 ("Liver", ["liver","hepat","bile","gallbladder"]),
 ("Kidney / urinary", ["kidney","renal","bladder","ureter","urethra","nephron"]),
 ("Breast", ["breast","mammary"]),
 ("Eye", ["retina","eye","cornea","macula","fovea","choroid","sclera","iris","lens","trabecular","conjunctiva","lacrimal","pigment epithelium","optic","ocular","limbus","ciliary"]),
 ("Skin", ["skin","dermis","epiderm","scalp"]),
 ("Pancreas", ["pancrea","islet"]),
 ("Reproductive / placenta", ["ovary","uter","endometri","fallopian","testis","prostate","cervix","vagina","myometri","placenta","decidua","chorion","epididym","gonad","umbilical","yolk","embryo"]),
 ("Muscle / bone / fat", ["muscle","bone","cartilage","tendon","joint","synovi","adipose","fat","ligament","skeletal"]),
]
def organ(label):
    l = label.lower()
    if "bone marrow" in l: return "Blood / immune"
    for name, keys in MAP[1:] + MAP[:1]:
        if any(k in l for k in keys): return name
    return "Other / unassigned"
cx = collections.Counter(); other = collections.Counter()
for x in H:
    for o in {organ(t["label"]) for t in x["tissue"]}: cx[o] += 1
    for t in x["tissue"]:
        if organ(t["label"]) == "Other / unassigned": other[t["label"]] += 1
noeth = sum(1 for x in H if not ({e["label"] for e in x["self_reported_ethnicity"]} - {"na", "unknown"}))
dis = collections.Counter()
for x in H:
    dl = {s["label"] for s in x["disease"]}
    dis["normal" if dl == {"normal"} else ("disease" if "normal" not in dl else "both")] += 1
orgn = collections.Counter(o["label"] for x in D for o in x["organism"])
NUM = {"pubmed_total_2021_2025": S5("all"), "pubmed_by_year": {y: P["all"][y] for y in range(2016, 2026)},
       "sum5": {k: S5(k) for k in P}, "pct5": {k: round(100 * S5(k) / S5("all"), 1) for k in P},
       "pct_by_year": {k: {y: round(100 * P[k][y] / P["all"][y], 1) for y in YR} for k in P},
       "cxg": {"datasets": len(D), "collections": len({x["collection_id"] for x in D}), "human_datasets": len(H),
               "organism_datasets": dict(orgn), "organ_datasets": dict(cx), "no_ethnicity": noeth,
               "no_ethnicity_pct": round(100 * noeth / len(H), 1), "disease": dict(dis),
               "primary_cells": sum(x.get("primary_cell_count") or 0 for x in D),
               "other_top": other.most_common(15)}}
json.dump(NUM, open("data/numbers9.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

KO = {"Records per year": "연도별 PubMed 문헌 수", "Share of records (%)": "해당 연도 문헌 중 비율 (%)", "Share of records mentioning term (%)": "해당 용어를 언급한 문헌 비율 (%)", "Interpretability (not a verification level)": "해석 가능성 (검증 단계 아님)", "Cancer": "암", "Colon/intestine": "대장·소장", "Blood": "혈액", "Cancer: share of all datasets / all records": "암: 전체 데이터셋·전체 문헌 대비 비율", "Organs: share among the 11 organs": "장기: 11개 장기 안에서의 비율", "Share (%)": "비율 (%)", "Public human single-cell datasets (CZ CELLxGENE)": "공개 사람 단일세포 데이터셋 (CZ CELLxGENE)", "Deep learning RNA-seq records (PubMed, 2021–2025)": "딥러닝 RNA-seq 문헌 (PubMed, 2021–2025)", "Share of records (%), 2021–2025": "문헌 중 비율 (%), 2021–2025", "Normal tissue only": "정상 조직만", "Normal and disease": "정상+질환", "Share of 1,644 human datasets (%)": "사람 데이터셋 1,644개 중 비율 (%)","Publications per year": "연도별 논문 수", "Year": "연도", "Single-cell": "단일세포", "Spatial": "공간", "Bulk": "벌크",
 "Share of publications (%)": "해당 연도 논문 중 비율 (%)", "Autoencoder / variational": "오토인코더·변분", "Graph neural network": "그래프 신경망",
 "Transformer / foundation / language model": "트랜스포머·파운데이션·언어 모델", "Convolutional": "합성곱", "Contrastive": "대조학습", "GAN": "GAN", "Diffusion": "확산 모델",
 "Review window (2021–2025)": "검토 기간 (2021–2025)", "Publications, 2021–2025": "논문 수, 2021–2025", "Human datasets in CELLxGENE": "CELLxGENE 사람 데이터셋 수",
 "Brain / nervous system": "뇌·신경계", "Blood / immune": "혈액·면역", "Lung / airway": "폐·기도", "Heart / vessel": "심장·혈관", "Gut": "소화관", "Liver": "간",
 "Kidney / urinary": "신장·요로", "Breast": "유방", "Eye": "눈", "Skin": "피부", "Pancreas": "췌장", "Reproductive / placenta": "생식기관·태반", "Muscle / bone / fat": "근육·뼈·지방",
 "Brain": "뇌", "Blood / marrow": "혈액·골수", "Lung": "폐", "Heart": "심장", "Colon / intestine": "대장·소장", "Kidney": "신장", "Ovary": "난소", "Stomach": "위", "Bladder": "방광",
 "Prostate": "전립선", "Bone": "뼈", "Thyroid": "갑상선", "Skeletal muscle": "골격근", "Embryo / placenta": "배아·태반",
 "Cancer-related": "암 관련", "Human / patient": "사람·환자", "Mouse": "마우스", "Plant": "식물", "Other model organisms": "기타 모델 생물",
 "No ancestry label": "인종·조상 정보 없음", "Healthy donors only": "정상 조직만", "Disease only": "질환만", "Healthy and disease": "정상+질환",
 "Share of DL transcriptomics papers (%)": "딥러닝 전사체 논문 중 비율 (%)", "Share of human datasets (%)": "사람 데이터셋 중 비율 (%)",
 "Benchmark": "벤치마크", "Experimental assay": "실험 검증", "External / independent data": "외부·독립 데이터", "Cross-validation": "교차검증", "Prospective / clinical trial": "전향적·임상시험", "Interpretability": "해석 가능성",
 "Share of publications mentioning term (%)": "해당 용어를 언급한 논문 비율 (%)"}
def T(s, lang): return KO.get(s, s) if lang == "ko" else s

def setup(lang):
    plt.rcParams.update({"font.family": "Malgun Gothic" if lang == "ko" else "Arial", "font.size": 8, "axes.spines.top": False,
        "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.unicode_minus": False, "pdf.fonttype": 42, "svg.fonttype": "none"})
def panel(ax, letter): ax.text(-0.16, 1.06, letter, transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom")
def save(fig, name, lang):
    fig.savefig(f"fig9/{name}_{lang}.png", dpi=400, bbox_inches="tight", facecolor="white")
    fig.savefig(f"fig9/{name}_{lang}.pdf", bbox_inches="tight"); plt.close(fig)

# ---------- Figure 1: schematic ----------
F1 = {"en": {"h": ["Samples and sequencing", "Bioinformatic processing", "Deep learning tasks"],
  "a": [("Bulk RNA-seq", "tissue-level average expression"), ("Single-cell / single-nucleus", "RNA-seq; one profile per cell"), ("Spatial transcriptomics", "expression with tissue coordinates"), ("Perturbation screens", "after genetic or drug perturbation")],
  "b": ["Quality control and read alignment", "Gene-level quantification (count matrix)", "Normalization and batch handling", "Dimensionality reduction and clustering", "Differential expression and annotation"],
  "c": [("Representation and integration", "denoising, integration, reference mapping"), ("Annotation and deconvolution", "cell-type labels, cell-type fractions"), ("Spatial analysis", "spatial domains, mapping cells to tissue"), ("Prediction", "perturbation response, sequence-to-expression"), ("Clinical association", "subtype, drug response, survival")],
  "foot": "Public resources used for training and evaluation: GTEx, TCGA, Human Cell Atlas, CZ CELLxGENE, scPerturb"},
 "ko": {"h": ["시료와 시퀀싱", "생물정보학 처리", "딥러닝 과제"],
  "a": [("벌크 RNA-seq", "조직 단위 평균 발현"), ("단일세포·단일핵 RNA-seq", "세포 하나당 발현 프로파일 하나"), ("공간 전사체", "조직 내 좌표가 붙은 발현"), ("교란 스크린", "유전자·약물 교란 뒤의 발현")],
  "b": ["품질 관리와 리드 정렬", "유전자 단위 정량 (count 행렬)", "정규화와 배치 처리", "차원 축소와 군집화", "차등 발현 분석과 주석"],
  "c": [("표현 학습과 통합", "잡음 제거, 배치 통합, 참조 매핑"), ("주석과 디컨볼루션", "세포 유형 표지, 세포 유형 비율"), ("공간 분석", "공간 도메인, 세포의 조직 내 배치"), ("예측", "교란 반응, 서열·영상 기반 발현 예측"), ("임상 연관", "아형, 약물 반응, 생존")],
  "foot": "학습과 평가에 쓰이는 공용 자원: GTEx, TCGA, Human Cell Atlas, CZ CELLxGENE, scPerturb"}}
def fig1(lang):
    setup(lang); t = F1[lang]
    fig, ax = plt.subplots(figsize=(7.2, 4.3)); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")
    cols = [(1, 29, C["blue"]), (35.5, 29, C["grey"]), (70, 29, C["orange"])]
    for (x, w, col), h in zip(cols, t["h"]):
        ax.add_patch(FancyBboxPatch((x, 53), w, 5, boxstyle="square,pad=0", fc=col, ec="none"))
        ax.text(x + w / 2, 55.5, h, ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    def box(x, y, w, h, title, sub=None, ec="#555555"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc="white", ec=ec, lw=0.8))
        if sub:
            ax.text(x + 1.2, y + h * 0.66, title, ha="left", va="center", fontsize=7.6 if lang == "ko" else 7.0, fontweight="bold", color=C["ink"])
            ax.text(x + 1.2, y + h * 0.28, sub, ha="left", va="center", fontsize=6.6 if lang == "ko" else 6.0, color="#444444")
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=7.4 if lang == "ko" else 6.5, color=C["ink"])
    for i, (a, s) in enumerate(t["a"]): box(1, 41 - i * 11.3, 29, 9.3, a, s, C["blue"])
    for i, b in enumerate(t["b"]):
        y = 43.6 - i * 9.0; box(35.5, y, 29, 6.8, b)
        if i < 4: ax.add_patch(FancyArrowPatch((50, y), (50, y - 2.2), arrowstyle="-|>", mutation_scale=7, lw=0.7, color="#555555"))
    for i, (a, s) in enumerate(t["c"]): box(70, 43.6 - i * 9.0, 29, 6.8, a, s, C["orange"])
    for x in (30.4, 64.9): ax.add_patch(FancyArrowPatch((x, 28), (x + 4.7, 28), arrowstyle="-|>", mutation_scale=10, lw=1.0, color=C["ink"]))
    ax.plot([1, 99], [3.6, 3.6], color="#888888", lw=0.5); ax.text(50, 1.5, t["foot"], ha="center", va="center", fontsize=7, color="#333333")
    save(fig, "Figure_1", lang)

# ---------- Figure 2: trend ----------
def fig2(lang):
    setup(lang); fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"wspace": 0.42})
    ax = axs[0]; ys = list(range(2016, 2026)); v = [P["all"][y] for y in ys]
    ax.bar(ys, v, color=[C["blue"] if y >= 2021 else C["light"] for y in ys], width=0.75)
    for y, n in zip(ys, v):
        if y >= 2021: ax.text(y, n + 15, str(n), ha="center", fontsize=6.5)
    ax.set_xticks(ys); ax.set_xticklabels([str(y)[2:] for y in ys]); ax.set_xlabel(T("Year", lang)); ax.set_ylabel(T("Records per year", lang)); panel(ax, "A")
    ax.text(0.03, 0.93, T("Review window (2021–2025)", lang), transform=ax.transAxes, fontsize=6.5, color=C["blue"])
    ax = axs[1]
    for k, lab, col in [("mod_single", "Single-cell", C["blue"]), ("mod_spatial", "Spatial", C["orange"]), ("mod_bulk", "Bulk", C["grey"])]:
        ax.plot(YR, [P[k][y] for y in YR], marker="o", ms=3.5, lw=1.3, color=col); ax.text(2025.12, P[k][2025], T(lab, lang), color=col, va="center", fontsize=7)
    ax.set_xlim(2020.7, 2026.6); ax.set_xticks(YR); ax.set_xticklabels([str(y)[2:] for y in YR]); ax.set_xlabel(T("Year", lang)); ax.set_ylabel(T("Records per year", lang)); panel(ax, "B")
    ax = axs[2]
    arch = [("arch_ae", "Autoencoder / variational", C["blue"]), ("arch_tf", "Transformer / foundation / language model", C["red"]), ("arch_gnn", "Graph neural network", C["teal"]),
            ("arch_cnn", "Convolutional", C["grey"]), ("arch_contrast", "Contrastive", C["purple"]), ("arch_diff", "Diffusion", C["olive"]), ("arch_gan", "GAN", C["brown"])]
    for k, lab, col in arch:
        ax.plot(YR, [100 * P[k][y] / P["all"][y] for y in YR], marker="o", ms=3, lw=1.2, color=col, label=T(lab, lang))
    ax.set_xticks(YR); ax.set_xticklabels([str(y)[2:] for y in YR]); ax.set_xlabel(T("Year", lang)); ax.set_ylabel(T("Share of records (%)", lang)); panel(ax, "C")
    ax.legend(frameon=False, fontsize=5.6, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=2, handlelength=1.4, columnspacing=0.8)
    save(fig, "Figure_2", lang)

# ---------- Figure 3: research vs public data ----------
import re as _re
CA_DATA = _re.compile(r"carcinoma|cancer|tumou?r|neoplas|leuka?emia|lymphoma|melanoma|glioma|glioblastoma|sarcoma|myeloma|blastoma|mesothelioma", _re.I)
N_CA_DATA = sum(1 for d in H if any(CA_DATA.search(x["label"]) and "benign" not in x["label"].lower() for x in d["disease"]))
ORG11 = [("brain", "org_brain", "Brain / nervous system", "Brain"), ("blood", "org_blood", "Blood / immune", "Blood"), ("breast", "org_breast", "Breast", "Breast"),
         ("lung", "org_lung", "Lung / airway", "Lung"), ("liver", "org_liver", "Liver", "Liver"), ("gut", "org_gut", "Gut", "Colon/intestine"),
         ("kidney", "org_kidney", "Kidney / urinary", "Kidney"), ("heart", "org_heart", "Heart / vessel", "Heart"), ("pancreas", "org_pancreas", "Pancreas", "Pancreas"),
         ("skin", "org_skin", "Skin", "Skin"), ("eye", "org_eye", "Eye", "Eye")]
D_SUM = sum(cx[c] for _, _, c, _ in ORG11); P_SUM = sum(S5(k) for _, k, _, _ in ORG11)
ROWS = sorted([(lab, 100 * cx[c] / D_SUM, 100 * S5(k) / P_SUM) for _, k, c, lab in ORG11], key=lambda t: t[2])
NUM["fig3"] = {"cancer_data_n": N_CA_DATA, "cancer_data_pct": round(100 * N_CA_DATA / len(H), 1), "cancer_records_pct": round(100 * S5("dis_cancer") / S5("all"), 1),
               "organs": {lab: {"data_pct": round(d, 1), "records_pct": round(p, 1)} for lab, d, p in ROWS}}
json.dump(NUM, open("data/numbers9.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from matplotlib.patches import Patch
DATA, PAPER = "#9e9e9e", "#2c6fbb"
def fig3(lang):
    setup(lang); plt.rcParams["axes.spines.left"] = False
    fig = plt.figure(figsize=(7.2, 5.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1.5, len(ROWS) * 1.3], wspace=0.55, hspace=0.12)
    a0 = fig.add_subplot(gs[0, 0]); a1 = fig.add_subplot(gs[1, 0], sharex=a0); h = 0.42
    def pair(ax, y, d, p, off):
        for dy, val, col in ((+h / 2, d, DATA), (-h / 2, p, PAPER)):
            ax.barh(y + dy, val, height=h, color=col, zorder=2)
            ax.text(val + off, y + dy, f"{val:.1f}", va="center", fontsize=6.3, color=C["ink"])
    pair(a0, 0, 100 * N_CA_DATA / len(H), 100 * S5("dis_cancer") / S5("all"), 0.6)
    a0.set_yticks([0]); a0.set_yticklabels([T("Cancer", lang)]); a0.set_ylim(-0.75, 0.75)
    a0.spines["bottom"].set_visible(False); a0.tick_params(axis="x", length=0, labelbottom=False)
    a0.set_title(T("Cancer: share of all datasets / all records", lang), loc="left", fontsize=7, color="#555555", pad=2)
    for i, (lab, d, p) in enumerate(ROWS): pair(a1, i * 1.3, d, p, 0.3)
    a1.set_yticks([i * 1.3 for i in range(len(ROWS))]); a1.set_yticklabels([T(l, lang) for l, _, _ in ROWS])
    a1.set_ylim(-0.7, (len(ROWS) - 1) * 1.3 + 0.7); a1.set_xlim(0, 40)
    a1.set_title(T("Organs: share among the 11 organs", lang), loc="left", fontsize=7, color="#555555", pad=2); a1.set_xlabel(T("Share (%)", lang))
    for ax in (a0, a1): ax.tick_params(axis="y", length=0); ax.grid(axis="x", color="#e6e6e6", lw=0.6, zorder=0)
    a0.legend(handles=[Patch(color=DATA, label=T("Public human single-cell datasets (CZ CELLxGENE)", lang)), Patch(color=PAPER, label=T("Deep learning RNA-seq records (PubMed, 2021–2025)", lang))],
              loc="lower left", bbox_to_anchor=(-0.25, 1.3), frameon=False, fontsize=6.8)
    a0.text(-0.28, 1.25, "A", transform=a0.transAxes, fontsize=11, fontweight="bold", va="bottom")
    plt.rcParams["axes.spines.left"] = True
    # B: species
    ax = fig.add_subplot(gs[0:2, 1].subgridspec(2, 1, hspace=0.55)[0])
    it = [("sp_human", "Human / patient"), ("sp_mouse", "Mouse"), ("sp_plant", "Plant"), ("sp_zebrafish", "Other model organisms")]
    it = sorted(it, key=lambda t: S5(t[0])); v = [100 * S5(k) / S5("all") for k, _ in it]
    ax.barh(range(len(it)), v, color=PAPER, height=0.6); ax.set_yticks(range(len(it))); ax.set_yticklabels([T(l, lang) for _, l in it], fontsize=7)
    for i, n in enumerate(v): ax.text(n + 0.8, i, f"{n:.1f}", va="center", fontsize=6.3)
    ax.set_xlabel(T("Share of records (%), 2021–2025", lang)); ax.set_xlim(0, 50); panel(ax, "B")
    # C: human datasets, ancestry and disease
    ax = fig.add_subplot(gs[0:2, 1].subgridspec(2, 1, hspace=0.55)[1]); n = len(H)
    it = [("No ancestry label", noeth), ("Normal tissue only", dis["normal"]), ("Normal and disease", dis["both"]), ("Disease only", dis["disease"])][::-1]
    v = [100 * c / n for _, c in it]
    ax.barh(range(len(it)), v, color=DATA, height=0.6); ax.set_yticks(range(len(it))); ax.set_yticklabels([T(l, lang) for l, _ in it], fontsize=7)
    ax.axhline(2.5, color="#bbbbbb", lw=0.6, ls=":")
    for i, x in enumerate(v): ax.text(x + 1.2, i, f"{x:.1f}", va="center", fontsize=6.3)
    ax.set_xlabel(T("Share of 1,644 human datasets (%)", lang)); ax.set_xlim(0, 80); panel(ax, "C")
    save(fig, "Figure_3", lang)

# ---------- Figure 4: verification ----------
F4 = {"en": {"lv": [("1  Internal validation", "hold-out split or cross-validation within the training data"), ("2  Independent benchmark", "many methods and datasets, third-party evaluation"),
   ("3  Comparison with simple baselines", "linear model, mean of training data, untrained embedding"), ("4  Out-of-distribution data", "unseen cell type, perturbation, donor, cohort or platform"),
   ("5  Experimental confirmation", "new assay designed to test a model prediction"), ("6  Prospective or clinical evaluation", "pre-specified use in patients")], "arrow": "strength of evidence"},
 "ko": {"lv": [("1  내부 검증", "학습 데이터 안에서의 분할 또는 교차검증"), ("2  독립 벤치마크", "같은 과제를 여러 방법·데이터로 제3자가 평가"),
   ("3  단순 기준선과의 비교", "선형 모델, 학습 데이터 평균, 학습하지 않은 임베딩"), ("4  분포 밖 데이터", "보지 못한 세포 유형·교란·공여자·코호트·플랫폼"),
   ("5  실험적 확인", "모델 예측을 시험하도록 설계한 새 실험"), ("6  전향적·임상 평가", "환자 대상의 사전 지정된 사용")], "arrow": "근거의 강도"}}
def fig4(lang):
    setup(lang); fig = plt.figure(figsize=(7.2, 3.1)); gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1], wspace=0.28)
    ax = fig.add_subplot(gs[0, 0]); ax.set_xlim(0, 100); ax.set_ylim(0, 66); ax.axis("off"); ax.text(-0.02, 1.02, "A", transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom")
    shades = ["#e4ecf3", "#cfdcea", "#b7cbdf", "#9db8d3", "#7fa2c5", "#5f8ab5"]
    for i, (a, s) in enumerate(F4[lang]["lv"]):
        y = 1 + i * 10.6
        ax.add_patch(FancyBboxPatch((9, y), 90, 9.2, boxstyle="square,pad=0", fc=shades[i], ec="white", lw=0.8))
        ax.text(11, y + 6.1, a, fontsize=7.6, fontweight="bold", va="center", color=C["ink"]); ax.text(11, y + 2.6, s, fontsize=6.4, va="center", color="#222222")
    ax.add_patch(FancyArrowPatch((4, 2), (4, 63.5), arrowstyle="-|>", mutation_scale=10, lw=1.0, color=C["ink"]))
    ax.text(1.5, 33, F4[lang]["arrow"], rotation=90, va="center", ha="center", fontsize=7)
    ax = fig.add_subplot(gs[0, 1])
    it = [("ver_interp", "Interpretability (not a verification level)", C["grey"]), ("ver_bench", "Benchmark", C["blue"]), ("ver_exp", "Experimental assay", C["orange"]), ("ver_external", "External / independent data", C["teal"]),
          ("ver_cv", "Cross-validation", C["purple"]), ("ver_prosp", "Prospective / clinical trial", C["red"])]
    for k, lab, col in it:
        ax.plot(YR, [100 * P[k][y] / P["all"][y] for y in YR], marker="o", ms=3, lw=1.2, color=col, label=T(lab, lang), ls="--" if k == "ver_interp" else "-")
    ax.set_xticks(YR); ax.set_xticklabels([str(y) for y in YR]); ax.set_ylim(0, 18); ax.set_xlabel(T("Year", lang)); ax.set_ylabel(T("Share of records mentioning term (%)", lang))
    ax.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, handlelength=1.4, columnspacing=0.8)
    ax.text(-0.2, 1.02, "B", transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom")
    save(fig, "Figure_4", lang)

for lang in ("en", "ko"):
    fig1(lang); fig2(lang); fig3(lang); fig4(lang)
print(json.dumps(NUM['fig3'], ensure_ascii=False))
