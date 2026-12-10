# -*- coding: utf-8 -*-
"""PubMed 연도별 건수 수집 (E-utilities esearch, 공개 질의)."""
import json, time, urllib.parse, urllib.request, sys
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
DL = '("deep learning"[tiab] OR "neural network"[tiab] OR "neural networks"[tiab] OR autoencoder*[tiab] OR transformer[tiab] OR transformers[tiab] OR "foundation model"[tiab] OR "foundation models"[tiab] OR "graph neural"[tiab] OR "language model"[tiab] OR "language models"[tiab])'
TX = '("RNA-seq"[tiab] OR "RNA sequencing"[tiab] OR "scRNA-seq"[tiab] OR "RNAseq"[tiab] OR transcriptom*[tiab])'
CORE = f"({DL} AND {TX} NOT review[pt])"
SUB = {
 "all": "",
 # modality
 "mod_single": '("single-cell"[tiab] OR "single cell"[tiab] OR "scRNA-seq"[tiab] OR "single-nucleus"[tiab] OR "snRNA-seq"[tiab])',
 "mod_spatial": '("spatial transcriptom*"[tiab] OR "spatially resolved"[tiab] OR Visium[tiab] OR MERFISH[tiab] OR "Slide-seq"[tiab] OR Xenium[tiab])',
 "mod_bulk": '("bulk"[tiab] OR TCGA[tiab] OR GTEx[tiab] OR microarray*[tiab])',
 # architecture
 "arch_ae": '(autoencoder*[tiab] OR "variational"[tiab])',
 "arch_gnn": '("graph neural"[tiab] OR "graph convolution*"[tiab] OR "graph attention"[tiab])',
 "arch_tf": '(transformer[tiab] OR transformers[tiab] OR "foundation model"[tiab] OR "foundation models"[tiab] OR "language model"[tiab] OR "language models"[tiab] OR "self-attention"[tiab])',
 "arch_cnn": '("convolutional neural"[tiab] OR CNN[tiab])',
 "arch_gan": '("generative adversarial"[tiab] OR GAN[tiab])',
 "arch_diff": '("diffusion model"[tiab] OR "diffusion models"[tiab] OR "denoising diffusion"[tiab])',
 "arch_contrast": '("contrastive learning"[tiab] OR "contrastive"[tiab])',
 # organ
 "org_brain": '(brain[tiab] OR cerebral[tiab] OR cortex[tiab] OR neuron*[tiab] OR glioma[tiab] OR glioblastoma[tiab] OR alzheimer*[tiab])',
 "org_blood": '(blood[tiab] OR PBMC*[tiab] OR leukemia[tiab] OR lymphoma[tiab] OR hematopoie*[tiab] OR "bone marrow"[tiab])',
 "org_breast": '(breast[tiab] OR mammary[tiab])',
 "org_lung": '(lung[tiab] OR pulmonary[tiab])',
 "org_liver": '(liver[tiab] OR hepat*[tiab])',
 "org_gut": '(colon[tiab] OR colorectal[tiab] OR intestin*[tiab] OR gut[tiab])',
 "org_kidney": '(kidney[tiab] OR renal[tiab])',
 "org_heart": '(heart[tiab] OR cardiac[tiab] OR cardiomyo*[tiab] OR myocardi*[tiab])',
 "org_pancreas": '(pancrea*[tiab] OR islet*[tiab])',
 "org_skin": '(skin[tiab] OR melanoma[tiab] OR dermat*[tiab])',
 "org_prostate": '(prostate[tiab] OR prostatic[tiab])',
 "org_stomach": '(stomach[tiab] OR gastric[tiab])',
 "org_ovary": '(ovary[tiab] OR ovarian[tiab])',
 "org_muscle": '("skeletal muscle"[tiab] OR myogen*[tiab])',
 "org_eye": '(retina*[tiab] OR eye[tiab] OR ocular[tiab])',
 "org_bladder": '(bladder[tiab] OR urothelial[tiab])',
 "org_thyroid": '(thyroid[tiab])',
 "org_bone": '(bone[tiab] NOT "bone marrow"[tiab])',
 "org_embryo": '(embryo*[tiab] OR placenta*[tiab])',
 # disease / species
 "dis_cancer": '(cancer*[tiab] OR tumor*[tiab] OR tumour*[tiab] OR carcinoma*[tiab] OR neoplasm*[tiab] OR glioma[tiab] OR glioblastoma[tiab] OR leukemia[tiab] OR lymphoma[tiab] OR melanoma[tiab])',
 "sp_human": '(human*[tiab] OR patient*[tiab])',
 "sp_mouse": '(mouse[tiab] OR mice[tiab] OR murine[tiab])',
 "sp_plant": '(plant*[tiab] OR arabidopsis[tiab] OR rice[tiab] OR maize[tiab])',
 "sp_zebrafish": '(zebrafish[tiab] OR drosophila[tiab] OR "C. elegans"[tiab] OR yeast[tiab])',
 # verification
 "ver_bench": '(benchmark*[tiab])',
 "ver_external": '("external validation"[tiab] OR "independent cohort"[tiab] OR "independent cohorts"[tiab] OR "external cohort"[tiab] OR "validation cohort"[tiab] OR "independent dataset"[tiab] OR "independent datasets"[tiab] OR "external dataset"[tiab] OR "external datasets"[tiab] OR "independent validation"[tiab])',
 "ver_cv": '("cross-validation"[tiab] OR "cross validation"[tiab])',
 "ver_exp": '("experimental validation"[tiab] OR "experimentally validated"[tiab] OR "validated experimentally"[tiab] OR qPCR[tiab] OR "RT-PCR"[tiab] OR "western blot"[tiab] OR knockdown[tiab] OR knockout[tiab] OR "in vitro"[tiab] OR "in vivo"[tiab] OR immunohistochem*[tiab])',
 "ver_prosp": '(prospective*[tiab] OR "clinical trial"[tiab])',
 "ver_interp": '(interpretab*[tiab] OR explainab*[tiab] OR SHAP[tiab])',
}
def count(term, y):
    q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 0,
                                "datetype": "pdat", "mindate": f"{y}/01/01", "maxdate": f"{y}/12/31"})
    for a in range(5):
        try:
            req = urllib.request.Request(BASE + "?" + q, headers={"User-Agent": "python-urllib"})
            return int(json.load(urllib.request.urlopen(req, timeout=60))["esearchresult"]["count"])
        except Exception as e:
            time.sleep(3 + 2 * a)
    raise RuntimeError(term)
out = {}
for k, s in SUB.items():
    term = CORE if not s else f"{CORE} AND {s}"
    out[k] = {}
    for y in range(2016, 2026):
        out[k][y] = count(term, y); time.sleep(0.4)
    print(k, out[k], flush=True)
json.dump({"core": CORE, "sub": SUB, "counts": out, "retrieved": time.strftime("%Y-%m-%d")},
          open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
