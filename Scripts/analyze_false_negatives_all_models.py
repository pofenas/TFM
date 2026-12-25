import json
from pathlib import Path
import numpy as np
import pandas as pd

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
NEW4 = ["efficientnet_b0", "efficientnet_b3", "vit_b16", "swin_t"]
R = Path("../Results")
P = R / "predictions"
OUT = R / "false_negatives"
OUT.mkdir(parents=True, exist_ok=True)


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
        n_images=("label", "size"), prob=(col, "mean"))


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json",
                        R / "thresholds" / f"{m}_val_internal.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    den = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return c - h, c + h


T = {m: load_study(m) for m in MODELS}
thr = {m: load_threshold(m) for m in MODELS}
base = T[MODELS[0]]
for m in MODELS[1:]:
    assert T[m].index.equals(base.index)

pos = base[base["label"] == 1]
FN = pd.DataFrame({m: (T[m].loc[pos.index, "prob"] < thr[m]) for m in MODELS})
PR = pd.DataFrame({m: T[m].loc[pos.index, "prob"] for m in MODELS})

rows = []
for m in MODELS:
    for reg, idx in pos.groupby("region").groups.items():
        k, n = int(FN.loc[idx, m].sum()), len(idx)
        lo, hi = wilson(k, n)
        rows.append(dict(model=m, region=reg, n_positive=n, fn=k,
                         fn_rate=k / n, ci_lo=lo, ci_hi=hi))
    k, n = int(FN[m].sum()), len(FN)
    lo, hi = wilson(k, n)
    rows.append(dict(model=m, region="GLOBAL", n_positive=n, fn=k,
                     fn_rate=k / n, ci_lo=lo, ci_hi=hi))
by_region = pd.DataFrame(rows)
by_region.to_csv(OUT / "fn_by_region.csv", index=False)

pd.set_option("display.width", 220)
print("== Tasa de falsos negativos por region (FN / positivos)")
print(by_region.pivot(index="region", columns="model", values="fn_rate")
      [MODELS].round(3).to_string())
print("\n== Numero de FN por modelo")
print(FN.sum().to_string())

print("\n== Probabilidad media del estudio: FN frente a TP (mediana)")
rows = []
for m in MODELS:
    rows.append(dict(model=m, threshold=thr[m],
                     median_prob_FN=PR.loc[FN[m], m].median(),
                     median_prob_TP=PR.loc[~FN[m], m].median(),
                     fn_below_half_thr=int((PR.loc[FN[m], m] < thr[m] / 2).sum()),
                     fn_total=int(FN[m].sum())))
print(pd.DataFrame(rows).round(3).to_string(index=False))

print("\n== Solapamiento: estudios patologicos segun numero de modelos que fallan")
k_all = FN.sum(axis=1)
print(k_all.value_counts().sort_index().to_string())
k_new = FN[NEW4].sum(axis=1)
print("\nFN en los 4 modelos nuevos:", int((k_new == 4).sum()),
      "| en alguno:", int((k_new >= 1).sum()))

print("\n== Jaccard entre conjuntos de FN")
J = pd.DataFrame(index=MODELS, columns=MODELS, dtype=float)
for a in MODELS:
    for b in MODELS:
        inter = (FN[a] & FN[b]).sum()
        uni = (FN[a] | FN[b]).sum()
        J.loc[a, b] = inter / uni if uni else np.nan
print(J.round(2).to_string())

print("\n== Swin-T: FN segun numero de imagenes del estudio")
g = pos.assign(fn=FN["swin_t"], n_cat=pos["n_images"].clip(upper=3))
print(g.groupby("n_cat")["fn"].agg(["sum", "size", "mean"]).round(3).to_string())

persist = pos[["region", "n_images"]].copy()
for m in NEW4:
    persist[f"prob_{m}"] = PR[m]
persist["n_models_fn_new4"] = k_new
persist = persist[persist["n_models_fn_new4"] >= 3].sort_values(
    "n_models_fn_new4", ascending=False)
persist.to_csv(OUT / "persistent_false_negatives.csv")
print(f"\nGuardados {len(persist)} estudios en persistent_false_negatives.csv")
neg = base[base["label"] == 0]
FP = pd.DataFrame({m: (T[m].loc[neg.index, "prob"] >= thr[m]) for m in MODELS})

regions = sorted(base["region"].unique()) + ["GLOBAL"]
rows = []
for m in MODELS:
    for reg in regions:
        if reg == "GLOBAL":
            ip, ineg = pos.index, neg.index
        else:
            ip = pos.index[pos["region"] == reg]
            ineg = neg.index[neg["region"] == reg]
        n_pos, n_neg = len(ip), len(ineg)
        fn = int(FN.loc[ip, m].sum())
        fp = int(FP.loc[ineg, m].sum())
        s_lo, s_hi = wilson(fn, n_pos)
        e_lo, e_hi = wilson(fp, n_neg)
        rows.append(dict(
            model=m, region=reg,
            n_positive=n_pos, fn=fn,
            sensitivity=1 - fn / n_pos, sens_lo=1 - s_hi, sens_hi=1 - s_lo,
            n_negative=n_neg, fp=fp,
            specificity=1 - fp / n_neg, spec_lo=1 - e_hi, spec_hi=1 - e_lo))
op = pd.DataFrame(rows)
op.to_csv(OUT / "region_operating_points.csv", index=False)

print("\n== Especificidad por region (umbral global de val_internal)")
print(op.pivot(index="region", columns="model", values="specificity")
      [MODELS].round(3).to_string())

print("\n== Swin-T: sensibilidad y especificidad por region con IC 95% (Wilson)")
sw = op[op["model"] == "swin_t"].copy()
sw["sensibilidad"] = sw.apply(
    lambda r: f"{r.sensitivity:.3f} [{r.sens_lo:.3f}-{r.sens_hi:.3f}] ({r.n_positive - r.fn}/{r.n_positive})", axis=1)
sw["especificidad"] = sw.apply(
    lambda r: f"{r.specificity:.3f} [{r.spec_lo:.3f}-{r.spec_hi:.3f}] ({r.n_negative - r.fp}/{r.n_negative})", axis=1)
print(sw[["region", "sensibilidad", "especificidad"]].to_string(index=False))