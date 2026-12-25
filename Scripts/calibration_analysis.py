import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import expit, logit
from sklearn.metrics import roc_auc_score

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
NAMES = {"simple_cnn": "CNN sencilla", "densenet169": "DenseNet-169",
         "efficientnet_b0": "EfficientNet-B0", "efficientnet_b3": "EfficientNet-B3",
         "vit_b16": "ViT-B/16", "swin_t": "Swin-T"}
R = Path("../Results")
P = R / "predictions"
OUT = R / "calibration"
OUT.mkdir(parents=True, exist_ok=True)
B, SEED, NB, EPS = 2000, 42, 10, 1e-6
METRICS = ["brier", "ece_uniform10", "ece_quantile10", "nll"]


def first_existing(paths):
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError([str(p) for p in paths])


def load_study(m, part):
    if part == "val_internal":
        f = R / "training" / m / "val_predictions_best.csv"
    else:
        f = first_existing([P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"])
    d = pd.read_csv(f)
    col = "prob" if "prob" in d.columns else "predicted_probability"
    return d.groupby("study_key").agg(label=("label", "first"),
                                      score=(col, "mean"))


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json",
                        R / "thresholds" / f"{m}_val_internal.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


def to_logit(p):
    return logit(np.clip(np.asarray(p, dtype=float), EPS, 1 - EPS))


def nll(Z, Y):
    return np.mean(np.logaddexp(0, Z) - Y * Z, axis=-1)


def fit_temperature(z, y):
    f = lambda lt: float(nll(z / np.exp(lt), y))
    r = minimize_scalar(f, bounds=(np.log(0.05), np.log(20)), method="bounded")
    return float(np.exp(r.x))


def brier(Pm, Y):
    return ((Pm - Y) ** 2).mean(-1)


def ece_uniform(Pm, Y, nb=NB):
    Pm, Y = np.atleast_2d(Pm), np.atleast_2d(Y)
    rows, n = Pm.shape
    idx = np.minimum((Pm * nb).astype(int), nb - 1) + np.arange(rows)[:, None] * nb
    sp = np.bincount(idx.ravel(), weights=Pm.ravel(), minlength=rows * nb).reshape(rows, nb)
    sy = np.bincount(idx.ravel(), weights=Y.ravel(), minlength=rows * nb).reshape(rows, nb)
    return np.abs(sy - sp).sum(1) / n


def ece_quantile(Pm, Y, nb=NB):
    Pm, Y = np.atleast_2d(Pm), np.atleast_2d(Y)
    rows, n = Pm.shape
    order = np.argsort(Pm, axis=1)
    Ps, Ys = np.take_along_axis(Pm, order, 1), np.take_along_axis(Y, order, 1)
    z = np.zeros((rows, 1))
    cp, cy = np.concatenate([z, np.cumsum(Ps, 1)], 1), np.concatenate([z, np.cumsum(Ys, 1)], 1)
    b = np.linspace(0, n, nb + 1).astype(int)
    sp, sy = cp[:, b[1:]] - cp[:, b[:-1]], cy[:, b[1:]] - cy[:, b[:-1]]
    return np.abs(sy - sp).sum(1) / n


def stage_metrics(Z, Y):
    Pm = expit(Z)
    return dict(brier=brier(Pm, Y), ece_uniform10=ece_uniform(Pm, Y),
                ece_quantile10=ece_quantile(Pm, Y), nll=nll(Z, Y))


def select_threshold(y, s, min_sens=0.95):
    thr = np.linspace(0.0, 1.0, 1001)
    pred = s[None, :] >= thr[:, None]
    tp = (pred & (y == 1)).sum(1)
    fn = (~pred & (y == 1)).sum(1)
    tn = (~pred & (y == 0)).sum(1)
    fp = (pred & (y == 0)).sum(1)
    sens, spec = tp / (tp + fn), tn / (tn + fp)
    cand = np.flatnonzero(sens >= min_sens)
    best = cand[np.lexsort((thr[cand], sens[cand], spec[cand]))[-1]]
    return float(thr[best])


def confusion(y, pred):
    tp = int((pred & (y == 1)).sum()); fn = int((~pred & (y == 1)).sum())
    tn = int((~pred & (y == 0)).sum()); fp = int((pred & (y == 0)).sum())
    return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                sensitivity=tp / (tp + fn), specificity=tn / (tn + fp))


def bin_points(Pm, y, nb=NB):
    order = np.argsort(Pm)
    chunks = np.array_split(order, nb)
    return (np.array([Pm[c].mean() for c in chunks]),
            np.array([y[c].mean() for c in chunks]))


data = {part: {m: load_study(m, part) for m in MODELS}
        for part in ("val_internal", "test_final")}
for part, d in data.items():
    ref = d[MODELS[0]]
    for m in MODELS[1:]:
        assert d[m].index.equals(ref.index)
        assert (d[m]["label"].values == ref["label"].values).all()

# 1) Temperatura: se ajusta solo en val_internal
temps, temp_info = {}, {}
for m in MODELS:
    v = data["val_internal"][m]
    y, z = v["label"].to_numpy(float), to_logit(v["score"])
    T = fit_temperature(z, y)
    temps[m] = T
    temp_info[m] = dict(T=T, nll_val_before=float(nll(z, y)),
                        nll_val_after=float(nll(z / T, y)))

# 2) Metricas con IC bootstrap, antes y despues
rows, auc_check = [], []
for part in ("val_internal", "test_final"):
    ref = data[part][MODELS[0]]
    y = ref["label"].to_numpy(float)
    n = len(y)
    IDX = np.random.default_rng(SEED).integers(0, n, size=(B, n))
    Yb = y[IDX]
    for m in MODELS:
        s = data[part][m]["score"].to_numpy()
        z, T = to_logit(s), temps[m]
        auc_before = roc_auc_score(y, s)
        auc_after = roc_auc_score(y, expit(z / T))
        auc_check.append(dict(model=m, partition=part, auroc_before=auc_before,
                              auroc_after=auc_after,
                              abs_diff=abs(auc_before - auc_after)))
        pb = stage_metrics(z[None, :], y[None, :])
        pa = stage_metrics(z[None, :] / T, y[None, :])
        bb = stage_metrics(z[IDX], Yb)
        ba = stage_metrics(z[IDX] / T, Yb)
        for k in METRICS:
            d = ba[k] - bb[k]
            lo_b, hi_b = np.percentile(bb[k], [2.5, 97.5])
            lo_a, hi_a = np.percentile(ba[k], [2.5, 97.5])
            lo_d, hi_d = np.percentile(d, [2.5, 97.5])
            rows.append(dict(model=m, partition=part, metric=k, T=T,
                             before=pb[k][0], before_lo=lo_b, before_hi=hi_b,
                             after=pa[k][0], after_lo=lo_a, after_hi=hi_a,
                             delta=pa[k][0] - pb[k][0], delta_lo=lo_d, delta_hi=hi_d,
                             after_in_sample=(part == "val_internal"),
                             n_studies=n))
res = pd.DataFrame(rows)
res.to_csv(OUT / "calibration_metrics.csv", index=False)
pd.DataFrame(auc_check).to_csv(OUT / "auroc_invariance_check.csv", index=False)
(OUT / "temperatures.json").write_text(json.dumps(temp_info, indent=2))

# 3) Figuras de fiabilidad
for part in ("val_internal", "test_final"):
    fig, axes = plt.subplots(2, 3, figsize=(13, 8), sharex=True, sharey=True)
    y = data[part][MODELS[0]]["label"].to_numpy(float)
    for ax, m in zip(axes.ravel(), MODELS):
        s = data[part][m]["score"].to_numpy()
        z, T = to_logit(s), temps[m]
        for Pm, lab, mk in ((expit(z), "antes", "o-"), (expit(z / T), "después", "s-")):
            xp, yp = bin_points(Pm, y)
            ax.plot(xp, yp, mk, label=lab)
        ax.plot([0, 1], [0, 1], "k--", lw=1)
        ax.set_title(f"{NAMES[m]} (T = {T:.2f})")
        ax.set_xlabel("Probabilidad media predicha")
        ax.set_ylabel("Fracción observada de patológicos")
    axes[0, 0].legend()
    fig.suptitle(f"Curvas de fiabilidad por estudio, 10 bins de igual frecuencia ({part})")
    fig.tight_layout()
    fig.savefig(OUT / f"reliability_{part}.png", dpi=200)
    plt.close(fig)

# 4) Efecto sobre umbral y punto de operacion en test_final
op_rows = []
for m in MODELS:
    v, t = data["val_internal"][m], data["test_final"][m]
    yv, yt = v["label"].to_numpy(int), t["label"].to_numpy(int)
    sv, st = v["score"].to_numpy(), t["score"].to_numpy()
    T, thr0 = temps[m], load_threshold(m)
    chk = select_threshold(yv, sv)
    if abs(chk - thr0) > 1e-9:
        print(f"AVISO {m}: umbral recalculado {chk} distinto del guardado {thr0}")
    cv, ct = expit(to_logit(sv) / T), expit(to_logit(st) / T)
    thr_equiv = float(expit(logit(np.clip(thr0, EPS, 1 - EPS)) / T))
    orig = confusion(yt, st >= thr0)
    equiv = confusion(yt, ct >= thr_equiv)
    changed = int(((st >= thr0) != (ct >= thr_equiv)).sum())
    thr_new = select_threshold(yv, cv)
    val_new = confusion(yv, cv >= thr_new)
    new = confusion(yt, ct >= thr_new)
    op_rows.append(dict(
        model=m, T=T, thr_original=thr0, thr_original_calibrated_scale=thr_equiv,
        decisions_changed_same_threshold=changed,
        thr_reselected_calibrated=thr_new,
        val_sens_reselected=val_new["sensitivity"], val_spec_reselected=val_new["specificity"],
        test_sens_original=orig["sensitivity"], test_spec_original=orig["specificity"],
        test_sens_reselected=new["sensitivity"], test_spec_reselected=new["specificity"],
        **{f"test_{k}_original": orig[k] for k in ("tp", "fp", "fn", "tn")},
        **{f"test_{k}_reselected": new[k] for k in ("tp", "fp", "fn", "tn")}))
op = pd.DataFrame(op_rows)
op.to_csv(OUT / "operating_point_after_calibration.csv", index=False)

# Resumen por consola
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
print("\n== Temperatura (ajustada en val_internal)")
print(pd.DataFrame(temp_info).T.round(4).to_string())
print("\n== Invariancia del AUROC (diferencia absoluta maxima)")
print(f"{pd.DataFrame(auc_check)['abs_diff'].max():.2e}")
for part in ("val_internal", "test_final"):
    sub = res[res["partition"] == part].copy()
    sub["antes"] = sub.apply(lambda r: f"{r.before:.4f} [{r.before_lo:.4f}-{r.before_hi:.4f}]", axis=1)
    sub["despues"] = sub.apply(lambda r: f"{r.after:.4f} [{r.after_lo:.4f}-{r.after_hi:.4f}]", axis=1)
    sub["delta"] = sub.apply(lambda r: f"{r.delta:+.4f} [{r.delta_lo:+.4f},{r.delta_hi:+.4f}]", axis=1)
    print(f"\n== {part}")
    for k in METRICS:
        print(f"-- {k}")
        print(sub[sub["metric"] == k].set_index("model").loc[MODELS, ["antes", "despues", "delta"]].to_string())
print("\n== Punto de operacion en test_final")
cols = ["model", "thr_original", "thr_original_calibrated_scale",
        "decisions_changed_same_threshold", "thr_reselected_calibrated",
        "test_sens_original", "test_spec_original",
        "test_sens_reselected", "test_spec_reselected"]
print(op[cols].round(4).to_string(index=False))