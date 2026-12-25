from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import average_precision_score, roc_auc_score

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
R = Path("../Results")
P = R / "predictions"
OUT = R / "bootstrap_all"
OUT.mkdir(parents=True, exist_ok=True)
B, SEED = 2000, 42
METRICS = ["auroc", "auprc", "sensitivity", "specificity", "ppv", "npv",
           "f1", "balanced_accuracy"]


def first_existing(paths):
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError([str(p) for p in paths])


def load_study(m):
    f = first_existing([P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"])
    d = pd.read_csv(f)
    col = "prob" if "prob" in d.columns else "predicted_probability"
    return d.groupby("study_key").agg(
        label=("label", "first"), region=("region", "first"),
        score=(col, "mean"))


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json",
                        R / "thresholds" / f"{m}_val_internal.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


def from_counts(tp, fp, fn, tn):
    tp, fp, fn, tn = (np.asarray(x, dtype=float) for x in (tp, fp, fn, tn))
    with np.errstate(all="ignore"):
        sens = tp / (tp + fn)
        spec = tn / (tn + fp)
        return dict(sensitivity=sens, specificity=spec,
                    ppv=tp / (tp + fp), npv=tn / (tn + fn),
                    f1=2 * tp / (2 * tp + fp + fn),
                    balanced_accuracy=(sens + spec) / 2)


def counts(pred, y):
    return ((pred & y).sum(-1), (pred & ~y).sum(-1),
            (~pred & y).sum(-1), (~pred & ~y).sum(-1))


def point_estimates(y, s, thr):
    out = dict(auroc=roc_auc_score(y, s), auprc=average_precision_score(y, s))
    yb = y.astype(bool)
    out.update(from_counts(*counts(s >= thr, yb)))
    return {k: float(v) for k, v in out.items()}


def boot_group(y, s, thr, rng_idx):
    n = len(y)
    Y = y[rng_idx].astype(bool)
    Sb = s[rng_idx]
    npos = Y.sum(1)
    valid = (npos > 0) & (npos < n)
    res = {}
    with np.errstate(all="ignore"):
        ranks = rankdata(Sb, axis=1)
        auc = ((ranks * Y).sum(1) - npos * (npos + 1) / 2) / (npos * (n - npos))
    res["auroc"] = np.where(valid, auc, np.nan)
    ap = np.full(len(Y), np.nan)
    for b in np.flatnonzero(valid):
        ap[b] = average_precision_score(Y[b], Sb[b])
    res["auprc"] = ap
    cm = from_counts(*counts(Sb >= thr, Y))
    for k, v in cm.items():
        res[k] = np.where(valid, v, np.nan)
    return res


studies = {m: load_study(m) for m in MODELS}
base = studies[MODELS[0]]
for m in MODELS[1:]:
    assert studies[m].index.equals(base.index)
    assert (studies[m]["label"].values == base["label"].values).all()
    assert (studies[m]["region"].values == base["region"].values).all()

labels = base["label"].astype(int).to_numpy()
regions = base["region"].to_numpy()
S = np.column_stack([studies[m]["score"].to_numpy() for m in MODELS])
thr = {m: load_threshold(m) for m in MODELS}

groups = [("GLOBAL", np.ones(len(labels), dtype=bool))]
groups += [(r, regions == r) for r in sorted(set(regions))]

rows = []
for g_i, (gname, mask) in enumerate(groups):
    y = labels[mask]
    n = len(y)
    rng = np.random.default_rng(SEED + g_i)
    idx = rng.integers(0, n, size=(B, n))
    for j, m in enumerate(MODELS):
        s = S[mask, j]
        est = point_estimates(y, s, thr[m])
        bt = boot_group(y, s, thr[m], idx)
        for k in METRICS:
            v = bt[k]
            ok = ~np.isnan(v)
            lo, hi = np.percentile(v[ok], [2.5, 97.5])
            rows.append(dict(model=m, region=gname, metric=k,
                             estimate=est[k], ci_lo=lo, ci_hi=hi,
                             n_studies=n, n_positive=int(y.sum()),
                             n_negative=int(n - y.sum()),
                             n_valid_bootstraps=int(ok.sum()),
                             threshold=thr[m]))
    print(f"{gname}: hecho", flush=True)

res = pd.DataFrame(rows)
res.to_csv(OUT / "test_final_metrics_ci.csv", index=False)

res["texto"] = res.apply(
    lambda r: f"{r.estimate:.3f} [{r.ci_lo:.3f}-{r.ci_hi:.3f}]", axis=1)
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
g = res[res["region"] == "GLOBAL"].pivot(index="model", columns="metric",
                                          values="texto")
print("\n== GLOBAL (test_final)")
print(g.loc[MODELS, METRICS].to_string())
a = res[res["metric"] == "auroc"].pivot(index="region", columns="model",
                                         values="texto")
print("\n== AUROC por region")
print(a[MODELS].to_string())