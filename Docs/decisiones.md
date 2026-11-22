# Decisiones metodológicas

## DEC-001 — Definición de las clases

- Fecha: 2026-10-06
- Decisión: `negative` se considera normal y `positive` se considera patológica.
- Justificación: es una formulación más precisa que asociar automáticamente la positividad a fractura.
- Estado: provisional, pendiente de revisión del tutor.

## DEC-002 — Verificación del dataset

- Fecha: 2026-10-06
- Decisión: verificar primero el tamaño y después el MD5.
- Justificación: evitar calcular MD5 cuando el archivo ya presenta una discrepancia de tamaño.
- Estado: completada.

## DEC-003 — Unidad de análisis para la auditoría descriptiva

- Fecha: 2026-10-17
- Decisión: realizar la auditoría descriptiva utilizando el estudio como unidad de análisis principal y la imagen como unidad complementaria.
- Justificación: en MURA v1.1, la etiqueta de normalidad o patología está asignada al estudio, no a cada imagen individual. Por ello, las frecuencias, proporciones y comprobaciones principales se calcularán a nivel de estudio. El análisis por imagen se mantendrá como información complementaria, útil para caracterizar el volumen de datos disponible y preparar el posterior pipeline de lectura y generación de lotes.
- Consecuencias:
  - La tabla principal resumirá el número de estudios, pacientes, estudios negativos y estudios positivos por partición y región anatómica.
  - La tabla complementaria resumirá el número de imágenes, imágenes negativas e imágenes positivas por partición y región anatómica.
  - Se comprobará si existen pacientes o estudios presentes simultáneamente en las particiones train y valid.
  - La etiqueta se codificará como `negative = 0` (normal) y `positive = 1` (patológica).
- Estado: decidida, pendiente de ejecución de la auditoría descriptiva.

## DEC-004 — Herramienta para la auditoría descriptiva

- Fecha: 2026-10-17
- Decisión: utilizar Python para la auditoría descriptiva inicial.
- Justificación: Python permite procesar de forma reproducible los ficheros `train_image_paths.csv` y `valid_image_paths.csv`, derivar las variables necesarias desde las rutas y generar tablas resumen a nivel de estudio e imagen.
- Consecuencias:
  - Se utilizará Python para leer los ficheros de rutas sin cabecera.
  - Se derivarán las variables `region`, `patient_id`, `study_id` y `label` a partir de las columnas de cada fila.
  - La auditoría se ejecutará primero en modo exploratorio, mostrando los resultados por consola; la generación de ficheros de salida se decidirá después de revisar los resultados.
- Estado: decidida, pendiente de implementación.
