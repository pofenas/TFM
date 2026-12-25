import argparse
import base64
import html
import io
from pathlib import Path
import json

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
NAMES = {"simple_cnn": "CNN sencilla", "densenet169": "DenseNet-169",
         "efficientnet_b0": "EfficientNet-B0", "efficientnet_b3": "EfficientNet-B3",
         "vit_b16": "ViT-B/16", "swin_t": "Swin-T"}
R = Path("../Results")
P = R / "predictions"


def first_existing(paths):
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError([str(p) for p in paths])


def prob_col(d):
    return "prob" if "prob" in d.columns else "predicted_probability"


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json",
                        R / "thresholds" / f"{m}_val_internal.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


def encode(path, max_side, contrast):
    img = Image.open(path).convert("L")
    if contrast:
        img = ImageOps.autocontrast(img, cutoff=1)
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-models", type=int, default=4)
    ap.add_argument("--image-root", default="..")
    ap.add_argument("--max-side", type=int, default=700)
    ap.add_argument("--contrast", action="store_true",
                    help="muestra tambien una version con autocontraste")
    ap.add_argument("--output", default="../Results/false_negatives/review_false_negatives.html")
    args = ap.parse_args()

    raw = {}
    for m in MODELS:
        f = first_existing([P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"])
        raw[m] = pd.read_csv(f)
    thr = {m: load_threshold(m) for m in MODELS}

    st = {}
    for m, d in raw.items():
        st[m] = d.groupby("study_key").agg(label=("label", "first"),
                                           region=("region", "first"),
                                           n_images=("label", "size"),
                                           prob=(prob_col(d), "mean"))
    base = st[MODELS[0]]
    for m in MODELS[1:]:
        assert st[m].index.equals(base.index)

    pos = base[base["label"] == 1].index
    PR = pd.DataFrame({m: st[m].loc[pos, "prob"] for m in MODELS})
    FN = pd.DataFrame({m: PR[m] < thr[m] for m in MODELS})
    k = FN.sum(axis=1)
    common_pec3 = FN["simple_cnn"] & FN["densenet169"]

    print("Estudios patologicos segun numero de modelos que fallan:")
    print(k.value_counts().sort_index().to_string())
    print(f"FN comunes CNN-DenseNet (PEC3): {int(common_pec3.sum())}")
    for t in (6, 5, 4):
        print(f">= {t} modelos: {int((k >= t).sum())}")

    sel = k[k >= args.min_models]
    img_ref = raw["swin_t"][["study_key", "image_path"]].copy()
    img_ref["p_swin"] = raw["swin_t"][prob_col(raw["swin_t"])]
    img_ref = img_ref[img_ref["study_key"].isin(sel.index)]

    root = Path(args.image_root)
    rows = []
    cards = {}
    for sk in sel.index:
        n_fail = int(sel[sk])
        region = base.loc[sk, "region"]
        imgs = img_ref[img_ref["study_key"] == sk].sort_values("image_path")
        score_rows = []
        for m in MODELS:
            fail = bool(FN.loc[sk, m])
            score_rows.append(
                f"<tr class='{'fn' if fail else 'ok'}'><td>{NAMES[m]}</td>"
                f"<td>{PR.loc[sk, m]:.3f}</td><td>{thr[m]:.3f}</td>"
                f"<td>{'No detectado' if fail else 'Detectado'}</td></tr>")
        figs = []
        for _, r in imgs.iterrows():
            cells = []
            for contrast in ([False, True] if args.contrast else [False]):
                try:
                    b64 = encode(root / r["image_path"], args.max_side, contrast)
                    cells.append(f"<img src='data:image/jpeg;base64,{b64}'>")
                except Exception as e:
                    cells.append(f"<div class='err'>No se pudo abrir: {html.escape(str(e))}</div>")
            figs.append(
                "<figure>" + "".join(cells) +
                f"<figcaption>{html.escape(r['image_path'])}<br>"
                f"Swin-T, probabilidad de la imagen: {r['p_swin']:.3f}</figcaption></figure>")
        flag = (" &middot; <span class='flag'>FN comun CNN-DenseNet (PEC3)</span>"
                if common_pec3[sk] else "")
        card = (
            f"<div class='card'><h3>{html.escape(sk)}"
            f"<span class='badge'>Falla en {n_fail} de 6 modelos</span></h3>"
            f"<p>Región: {region} &middot; Imágenes: {int(base.loc[sk, 'n_images'])}{flag}</p>"
            f"<table><tr><th>Modelo</th><th>Prob. media del estudio</th>"
            f"<th>Umbral</th><th>Resultado</th></tr>{''.join(score_rows)}</table>"
            f"<div class='imgs'>{''.join(figs)}</div></div>")
        cards.setdefault(n_fail, []).append((region, sk, card))
        rows.append(dict(study_key=sk, region=region,
                         n_images=int(base.loc[sk, "n_images"]),
                         n_models_fail=n_fail,
                         models_fail=";".join(m for m in MODELS if FN.loc[sk, m]),
                         common_cnn_densenet_pec3=bool(common_pec3[sk]),
                         **{f"prob_{m}": PR.loc[sk, m] for m in MODELS}))

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).sort_values(["n_models_fail", "region", "study_key"],
                                   ascending=[False, True, True]).to_csv(
        out.with_suffix(".csv"), index=False)

    summary = "".join(
        f"<li>Fallan exactamente {t} modelos: {len(cards.get(t, []))} estudios</li>"
        for t in sorted(cards, reverse=True))
    body = ""
    for t in sorted(cards, reverse=True):
        body += f"<h2>Fallan {t} de 6 modelos ({len(cards[t])} estudios)</h2>"
        body += "".join(c for _, _, c in sorted(cards[t]))
    css = ("body{font-family:sans-serif;margin:24px;max-width:1400px}"
           ".card{border:1px solid #bbb;border-radius:6px;padding:12px;margin:16px 0}"
           ".badge{background:#b00020;color:#fff;border-radius:4px;padding:2px 8px;"
           "margin-left:12px;font-size:14px}.flag{color:#8a5a00;font-weight:bold}"
           "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:3px 8px}"
           "tr.fn td{background:#fde0e0}tr.ok td{background:#e6f4e6}"
           ".imgs{display:flex;flex-wrap:wrap;gap:12px;margin-top:10px}"
           "figure{margin:0;max-width:700px}figure img{max-width:100%;display:block}"
           "figcaption{font-size:12px;color:#444}.err{color:#b00020}")
    out.write_text(
        f"<html><head><meta charset='utf-8'><title>Revision de falsos negativos</title>"
        f"<style>{css}</style></head><body>"
        f"<h1>Revisión visual de falsos negativos (test_final)</h1>"
        f"<p>Estudios patológicos que fallan al menos {args.min_models} de 6 modelos, "
        f"con el umbral seleccionado en val_internal.</p><ul>{summary}</ul>{body}"
        f"</body></html>", encoding="utf-8")
    print(f"Escrito {out} y {out.with_suffix('.csv')}")


if __name__ == "__main__":
    main()