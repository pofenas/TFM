import itertools
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
R = Path("../Results")
P = R / "predictions"
B, SEED = 2000, 42


def first_existing(paths):
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError(f"Ninguno existe: {[str(p) for p in paths]}")


def load_study(m):
    f = first_existing([P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"])
    d = pd.read_csv(f)
    col = "prob" if "prob" in d.columns else "predicted_probability"
    return d.groupby("study_key").agg(label=("label", "first"),
                                      score=(col, "mean"))


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json",
                        R / "thresholds" / f"{m}_val_internal.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


def boot_auc(S, Y):
    n = Y.shape[1]
    npos = Y.sum(1)
    out = np.empty((Y.shape[0], S.shape[1]))
    for j in range(S.shape[1]):
        ranks = rankdata(S[:, j][IDX], axis=1)
        out[:, j] = ((ranks * Y).sum(1) - npos * (npos + 1) / 2) / (npos * (n - npos))
    return out


def ci(x):
    return np.percentile(x, [2.5, 97.5])


studies = {m: load_study(m) for m in MODELS}
base = studies[MODELS[0]]
for m in MODELS[1:]:
    assert studies[m].index.equals(base.index), f"Estudios distintos en {m}"
    assert (studies[m]["label"].values == base["label"].values).all()

labels = base["label"].astype(int).to_numpy()
S = np.column_stack([studies[m]["score"].to_numpy() for m in MODELS])
thr = np.array([load_threshold(m) for m in MODELS])
n = len(labels)

rng = np.random.default_rng(SEED)
IDX = rng.integers(0, n, size=(B, n))
Y = labels[IDX]
assert (Y.sum(1) > 0).all() and (Y.sum(1) < n).all()

AUC = boot_auc(S, Y)
point_auc = np.array([roc_auc_score(labels, S[:, j]) for j in range(len(MODELS))])

rows = []
for j, m in enumerate(MODELS):
    pred = (S[:, j] >= thr[j])
    PJ = pred[IDX]
    sens = (PJ & (Y == 1)).sum(1) / (Y == 1).sum(1)
    spec = (~PJ & (Y == 0)).sum(1) / (Y == 0).sum(1)
    ps = (pred & (labels == 1)).sum() / (labels == 1).sum()
    pe = (~pred & (labels == 0)).sum() / (labels == 0).sum()
    a, s, e = ci(AUC[:, j]), ci(sens), ci(spec)
    rows.append(dict(model=m, threshold=thr[j],
                     auroc=point_auc[j], auroc_lo=a[0], auroc_hi=a[1],
                     sensitivity=ps, sens_lo=s[0], sens_hi=s[1],
                     specificity=pe, spec_lo=e[0], spec_hi=e[1]))
summary = pd.DataFrame(rows)

pairs = []
for i, j in itertools.combinations(range(len(MODELS)), 2):
    d = AUC[:, i] - AUC[:, j]
    lo, hi = ci(d)
    p = 2 * min((d <= 0).mean(), (d >= 0).mean())
    pairs.append(dict(model_a=MODELS[i], model_b=MODELS[j],
                      delta_auroc=point_auc[i] - point_auc[j],
                      ci_lo=lo, ci_hi=hi, p_boot=min(1.0, max(p, 1 / B))))
pw = pd.DataFrame(pairs)
order = pw["p_boot"].argsort().to_numpy()
m_tests = len(pw)
holm = np.empty(m_tests)
running = 0.0
for rank, k in enumerate(order):
    running = max(running, (m_tests - rank) * pw.loc[k, "p_boot"])
    holm[k] = min(1.0, running)
pw["p_holm"] = holm
pw = pw.sort_values("p_boot")

out = R / "comparison"
out.mkdir(parents=True, exist_ok=True)
summary.to_csv(out / "model_summary_test_final.csv", index=False)
pw.to_csv(out / "pairwise_auroc_test_final.csv", index=False)

pd.set_option("display.width", 200)
print(summary.round(4).to_string(index=False))
print()
print(pw.round(4).to_string(index=False))