# CONTEXTO PARA LA CONVERSACIÓN DE DOCUMENTACIÓN (PEC4, FASE 2)

Documento de traspaso generado al cerrar la FASE 1 (experimentos) de PEC4_lista_de_tareas.pdf. Resume decisiones, resultados, archivos y pendientes de la conversación anterior. Los números son los obtenidos en las salidas reales de los scripts. Lo no verificado se marca como PENDIENTE.

## 0. Instrucciones de trabajo
- Proyecto: TFM de Bioinformática y Bioestadística. Clasificación normal/anormal de radiografías de miembro superior (MURA v1.1), asumiendo la fractura como patología dominante.
- Cinco PECs, una conversación por PEC. Esta conversación (PEC4) pasa a la fase 2: documentación de la memoria.
- El usuario prefiere avanzar paso a paso, con respuestas concretas y scripts listos para ejecutar. Trabaja en Ubuntu, con entorno .venv, desde ~/Escritorio/UOC/Scripts. El repositorio lo gestiona él.
- Estilo de la memoria (guía EIMT): español, forma impersonal (sin primera persona), pasado, texto justificado, doble espaciado, páginas numeradas, índices de contenido/tablas/figuras, ecuaciones numeradas, todas las tablas y figuras citadas en el texto con pie descriptivo, ~60 páginas (máx. 90 sin anexos).
- La memoria presenta SEIS modelos: CNN sencilla, DenseNet-169 (de PEC3) y cuatro nuevos: EfficientNet-B0, EfficientNet-B3, ViT-B/16 y Swin-T. La lista de tareas dice "cuatro modelos" en varios puntos; debe leerse como los seis.
- No presentar como hecho ninguna inferencia que no salga de las tablas finales.

## 1. Estado de la lista de tareas
FASE 1 (A–E): concluida. A preparación, B entrenamiento, C evaluación, D calibración y E cierre experimental.
FASE 2 pendiente:
- F. Reestructuración y limpieza: mover resultados del capítulo 3 al 4 (el 3 queda solo con métodos, incluidas arquitecturas nuevas y calibración); pasar todo a pasado y quitar provisionalidad (resumen, abstract, 1.3–1.5, 3.7 con párrafo duplicado en futuro, 5.1, 6.3); eliminar marcadores [MIN]/[MAX], rótulos "Tabla 3.X"/"Tabla 4.X", tablas duplicadas (19 y 20 repiten 5 y 6), párrafos y figuras repetidos; corregir numeración y pies ("Figura 2: Figura 1"), tabla 7 descuadrada; citar todas las tablas y figuras; regenerar índices.
- G. Discusión y conclusiones: reescribir el capítulo 5 con los modelos y la calibración; comparar con el AUROC de MURA (0,929) y explicar la diferencia; discutir la utilidad de un cribado con especificidad en torno a 0,37–0,45; corregir "las siete regiones" (en muñeca ambos modelos de PEC3 dan 0,877); quitar de 6.2 la comparación media/máximo (ya realizada) y actualizar líneas de futuro; reescribir conclusiones (6.1) y seguimiento de planificación (6.3).
- H. Bibliografía 2022–2026: deep learning en radiografía musculoesquelética, resultados posteriores en MURA, EfficientNet/ViT/Swin en imagen médica, calibración; integrar en 2.11, discusión y bibliografía; verificar citas y bibliografía en ambos sentidos.
- I. Formato y entrega: formato de la guía, apartado 1.8 (uso de IA generativa), presentación de 20 min y vídeo sin cortes ni edición.

## 2. Protocolo experimental (para el capítulo de métodos)
- Datos: MURA v1.1 con particiones propias (splits_v5_perceptual_deduplicated: train_internal, val_internal, test_final), tras auditoría de imágenes y eliminación de duplicados exactos y perceptuales (T6, puntos 24–27). Partición interna con semilla 2026.
- Entrada: resolución 224×224 con redimensionado proporcional y relleno negro; conversión a RGB al cargar; normalización por imagen (media y desviación de cada imagen). Aumento de datos solo en entrenamiento: rotación ±10°, traslación 5 %, escala 0,95–1,05, brillo y contraste ±0,1.
- Entrenamiento (todos los modelos): BCEWithLogitsLoss, Adam, lote 64, semilla 2026, ReduceLROnPlateau (factor 0,5; paciencia 2), parada temprana por AUROC por estudio (media de probabilidades de las imágenes) en val_internal, máximo 15 épocas en los cuatro modelos nuevos; preentrenamiento ImageNet en los nuevos.
- Entorno previsto en la lista para el entrenamiento: RunPod, GPU RTX PRO 6000 Blackwell MIG 1g.24gb, PyTorch 2.8.0+cu128, torchvision 0.23.0+cu128. PENDIENTE confirmar versiones reales en Results/final/reproducibility/environment.json y requirements_frozen.txt.
- Mejor AUROC por estudio en val_internal (nuevos): EfficientNet-B0 0,88572; EfficientNet-B3 0,88435; ViT-B/16 0,88289; Swin-T 0,89062 (Swin-T agotó las 15 épocas). Los valores de CNN y DenseNet-169 vienen de PEC3.
- PENDIENTE: confirmar en Results/training/<modelo>/summary.json y config.json si constan tiempo de entrenamiento, pico de memoria de GPU, ajuste de hiperparámetros del transformer (la lista pide dejar constancia) y el checkpoint de cada modelo.

## 3. Método de evaluación
- Predicciones por imagen en val_internal y test_final; agregación por estudio con la media de probabilidades. Todas las métricas son por estudio.
- Umbral: se fija en val_internal con rejilla de 1001 valores (0 a 1), exigiendo sensibilidad ≥0,95 y maximizando especificidad (desempate: mayor sensibilidad, luego mayor umbral). Se aplica una sola vez a test_final.
- Métricas: AUROC, AUPRC, sensibilidad, especificidad, VPN, VPP, F1 y balanced accuracy, con IC95 % bootstrap por estudio (2.000 remuestreos, semilla 42), global y por región anatómica.
- Comparación pareada de AUROC entre los 6 modelos (15 pares) con bootstrap pareado y corrección de Holm. Resultados en la tabla tab_pairwise_auroc_holm.csv. PENDIENTE: leer los p-valores/IC ajustados reales antes de redactar cualquier afirmación de superioridad. La salida previa no se contrastó con una inferencia concreta.

## 4. Resultados principales en test_final
Test: 1.199 estudios (538 positivos, 661 negativos). Umbral fijado en val_internal.

| Modelo | AUROC [IC95 %] | Umbral | Sensibilidad | Especificidad |
|---|---|---|---|---|
| CNN sencilla | 0,809 [0,786–0,833] | 0,140 | 0,916 | 0,366 |
| DenseNet-169 | 0,867 [0,846–0,888] | 0,032 | 0,924 | 0,389 |
| EfficientNet-B0 | 0,877 [0,858–0,897] | 0,073 | 0,941 | 0,451 |
| EfficientNet-B3 | 0,887 [0,867–0,906] | 0,074 | 0,950 | 0,365 |
| ViT-B/16 | 0,874 [0,853–0,895] | 0,144 | 0,933 | 0,437 |
| Swin-T | 0,895 [0,876–0,913] | 0,114 | 0,937 | 0,446 |

- La CNN queda claramente por debajo. Los cinco modelos profundos tienen IC solapados; las diferencias entre ellos deben apoyarse en el contraste pareado, no en el solapamiento.
- Con sensibilidad ≥0,95 en validación, la especificidad en test queda en 0,37–0,45: el cribado resultante descarta pocos estudios normales. Relevante para la discusión (G).
- Regiones: la especificidad en hombro (Shoulder) es baja en todos los modelos. No presentar diferencias regionales como concluyentes sin contraste. Tablas: tab_fn_by_region.csv, tab_region_operating_points.csv.
- Referencia citada en la lista: AUROC de MURA original 0,929 (a discutir en G).

## 5. Análisis de falsos negativos
- Se usa un criterio único sobre los seis modelos. Entre los 538 estudios patológicos de test_final, nº de modelos que fallan (no detectan con su umbral): 0 → 450; 1 → 37; 2 → 12; 3 → 19; 4 → 8; 5 → 7; 6 → 5.
- Acumulados: fallan los 6 = 5 estudios; al menos 5 = 12; al menos 4 = 20; al menos 3 = 39.
- Los falsos negativos comunes de CNN y DenseNet-169 (PEC3) son 16 (se reproducen con los umbrales vigentes). No confundir con el archivo persistent_false_negatives.csv (16 estudios que fallan al menos 3 de los 4 modelos nuevos: 10 fallan los cuatro y 6 exactamente tres), anterior al criterio de seis modelos.
- Revisión visual (realizada por el autor, no radiólogo) de los 20 estudios que fallan al menos 4 de 6: en 2 hay una fractura bien evidente (detectada por 2 de los 6 modelos, es decir, del grupo "fallan exactamente 4"); en el resto no se identificó una alteración clara: o son hallazgos muy sutiles o podría haber errores de etiqueta. Limitación: sin adjudicación por especialista, no se puede distinguir entre ambas explicaciones. No se registraron anotaciones por estudio; la constancia es el informe HTML con CSV.
- Texto propuesto para la memoria (estilo impersonal): "Se revisaron visualmente los 20 estudios patológicos de test_final no detectados por al menos cuatro de los seis modelos (5 por los seis, 7 por cinco y 8 por cuatro). En dos de ellos se observó una fractura evidente, detectada por dos de los modelos. En los restantes no se identificó una anomalía clara: las alteraciones, si existen, son muy sutiles, o la etiqueta podría ser errónea. La revisión la realizó una persona sin formación radiológica, sin adjudicación por un especialista, por lo que no permite distinguir entre ambas explicaciones."

## 6. Calibración (apartado 2.9 de la memoria)
Método:
- Nivel de estudio. Escalado de temperatura sobre el logit de la probabilidad media del estudio (con recorte 1e-6), con T ajustada solo en val_internal minimizando el log-loss (T acotada entre 0,05 y 20). Al ser monótona, el AUROC no cambia (diferencia máxima 0,00 en los 12 casos).
- ECE con 10 bins de igual anchura y 10 de igual frecuencia; Brier y log-loss. IC95 % bootstrap por estudio (2.000 remuestreos, semilla 42), incluida la diferencia antes/después. En val_internal la calibración posterior es "en muestra" (T ajustada ahí).
Temperaturas (T>1 = modelos sobreconfiados) y log-loss en validación:

| Modelo | T | NLL val antes → después |
|---|---|---|
| CNN sencilla | 1,158 | 0,5381 → 0,5355 |
| DenseNet-169 | 1,647 | 0,4736 → 0,4321 |
| EfficientNet-B0 | 1,300 | 0,4128 → 0,4029 |
| EfficientNet-B3 | 1,176 | 0,4064 → 0,4024 |
| ViT-B/16 | 1,194 | 0,4270 → 0,4228 |
| Swin-T | 1,159 | 0,4018 → 0,3987 |

Resultados en test_final (antes → después de calibrar):

| Modelo | Brier | ECE (10 bins) | Log-loss |
|---|---|---|---|
| CNN sencilla | 0,2048 → 0,2013 | 0,1534 → 0,1345 | 0,5952 → 0,5848 |
| DenseNet-169 | 0,1506 → 0,1456 | 0,1093 → 0,0720 | 0,5293 → 0,4644 |
| EfficientNet-B0 | 0,1382 → 0,1357 | 0,0722 → 0,0491 | 0,4588 → 0,4340 |
| EfficientNet-B3 | 0,1311 → 0,1303 | 0,0605 → 0,0424 | 0,4295 → 0,4205 |
| ViT-B/16 | 0,1371 → 0,1371 | 0,0574 → 0,0493 | 0,4538 → 0,4416 |
| Swin-T | 0,1215 → 0,1219 | 0,0421 → 0,0381 | 0,4081 → 0,4029 |

Interpretación respaldada por los IC de la diferencia (test_final):
- Mejora clara (IC de la diferencia excluye 0) en Brier, ECE y log-loss: CNN sencilla, DenseNet-169 y EfficientNet-B0.
- EfficientNet-B3 y ViT-B/16: mejora solo en log-loss (en ECE de B3 el IC incluye ligeramente el 0; Brier sin cambio).
- Swin-T: sin cambio apreciable; ya estaba mejor calibrado (menor ECE y Brier de los seis).
- DenseNet-169 es el más sobreconfiado (T = 1,65) y el que más gana (log-loss −0,065).
- En val_internal (en muestra), el ECE de ViT-B/16 empeora (+0,014) aunque su log-loss mejora: la temperatura optimiza el log-loss, no el ECE, y el ECE con bins es ruidoso.
- Todos los modelos salen peor calibrados en test_final que en validación antes de calibrar. Posibles contribuciones: selección del mejor punto en validación y diferencias entre particiones; no separables con estos datos.
- La calibración residual persiste (CNN: ECE 0,13 en test tras calibrar); una sola T no corrige desajustes que no sean de escala.
Efecto sobre umbral y punto de operación (test_final):
- Transformando el umbral original con la misma T, las decisiones cambiadas son 0 en los seis modelos (equivalencia exacta por monotonicidad).
- Umbral equivalente en escala calibrada: CNN 0,173; DenseNet 0,112; B0 0,124; B3 0,104; ViT 0,184; Swin 0,146 (antes 0,032–0,144). La escala calibrada hace los umbrales más comparables entre modelos.
- Reseleccionar el umbral en validación con probabilidades calibradas da cambios de uno o dos estudios (granularidad de la rejilla): p. ej. CNN sensibilidad 0,9164 → 0,9145 y especificidad 0,3661 → 0,3691; resto con variaciones menores.
- Decisión adoptada: mantener umbrales y punto de operación originales como resultado principal; la calibración es análisis complementario (probabilidades más interpretables, sobre todo en DenseNet-169).

## 7. Reproducibilidad (semillas y software)
Semillas (Results/final/reproducibility/seeds_found.csv):
- 2026: partición interna (create_internal_split.py), entrenamiento de los seis modelos (train_model.py --seed; guardada en cada config.json), piloto RunPod, inferencia en test (predict_test.py), muestra de revisión visual estratificada.
- 20261123: hojas de revisión visual de duplicados perceptuales.
- 42: bootstrap (bootstrap_metrics.py: 42 en una partición y 43 en la otra; bootstrap_all_metrics.py: 42 + índice de grupo), compare_models.py y calibration_analysis.py.
- set_seed fija random, numpy y torch (incluida GPU). No se activó el determinismo de cuDNN: la repetición de un entrenamiento en GPU debería dar resultados muy parecidos pero no idénticos bit a bit. Declarar en la memoria.
Software y hardware: environment.json, requirements_frozen.txt, git_info.txt y scripts_sha256.csv en Results/final/reproducibility/. PENDIENTE: extraer de ahí las versiones exactas (Python, PyTorch, torchvision, timm, scikit-learn, etc.) para el apartado de métodos o anexo.

## 8. Archivos finales (Results/final/)
Tablas (tables/): tab_test_metrics_ci.csv; tab_model_summary_test.csv (6 filas); tab_pairwise_auroc_holm.csv (15 pares); tab_fn_by_region.csv; tab_region_operating_points.csv; tab_fn_persistent_new_models.csv; tab_fn_review_6models_min4.csv (20 estudios); tab_test_study_predictions_all_models.csv; tab_calibration_metrics.csv; tab_calibration_operating_point.csv; tab_calibration_auroc_invariance.csv; tab_calibration_temperatures.csv; tab_training_summary.csv; tab_training_config.csv; tab_training_metrics_by_epoch.csv; tab_thresholds_selected.csv.
Figuras (figures/): fig_training_curves_<modelo>.png (6); fig_confusion_matrix_test_<modelo>.png (6); fig_reliability_test_final.png; fig_reliability_val_internal.png; fig_roc_pr_test_final_all_models.png (script entregado; PENDIENTE confirmar que se ejecutó y volver a lanzar consolidate_results.py para actualizar el manifiesto).
Otros: review/review_false_negatives_6models_min4.html; MANIFEST.csv (hash SHA-256, tamaño, filas/columnas o dimensiones). La consolidación dio 37 archivos sin faltantes ni avisos de recuento.
Nombres de modelos: simple_cnn, densenet169, efficientnet_b0, efficientnet_b3, vit_b16, swin_t. Algunas fuentes antiguas tienen nombre distinto (test_final_simple_cnn.csv, test_final_densenet169.csv).
Fuera de la consolidación: final_evaluation/ (duplica test_final/ para CNN y DenseNet), aggregation_max/ (comparación media/máximo de PEC3), T5, T6_image_audit, pilot_runpod y point25-vieja (versión antigua).

## 9. Scripts creados o usados en esta conversación (formato del catálogo)
Columnas del catálogo: script, categoría, propósito, entradas, salidas, comando, notas.
- bootstrap_all_metrics.py: métricas globales y por región con IC bootstrap de los seis modelos (Results/bootstrap_all/).
- review_false_negatives.py: informe HTML con los estudios que fallan al menos N de 6 modelos (por defecto 4), con nº de modelos que fallan; --contrast opcional.
- calibration_analysis.py: calibración por estudio, escalado de temperatura, ECE/Brier/log-loss con IC y efecto sobre el umbral.
- record_environment.py: versiones, semillas, hashes de scripts y estado de git.
- consolidate_results.py: copia con nombres definitivos, tablas construidas por modelo y manifiesto.
- plot_roc_pr_all_models.py: curvas ROC y PR de los seis modelos con el punto del umbral.
Scripts previos relevantes: train_model.py, models_mura.py, mura_dataset.py, predict_test.py, select_threshold.py, apply_threshold.py, evaluate_models.py, evaluate_by_region.py, bootstrap_metrics.py, compare_models.py, analyze_false_negatives.py.

## 10. Cuestiones a cuidar al redactar
- Usar la comparación pareada real (tab_pairwise_auroc_holm.csv) para toda afirmación entre modelos profundos.
- Alinear todas las cifras con tab_test_metrics_ci.csv y MANIFEST.csv; no mezclar resultados de val_internal (selección de punto) con los de test_final (evaluación única).
- Mencionar limitaciones: revisión visual sin radiólogo; calibración "en muestra" en validación; determinismo parcial en GPU; especificidad baja con sensibilidad ≥0,95.
- Mantener separados los 16 falsos negativos comunes CNN–DenseNet (PEC3), los 16 de los modelos nuevos (≥3 de 4) y los 20 del criterio de seis modelos (≥4 de 6).
- Eliminar de la memoria las inferencias provisionales no respaldadas por salidas reales.
