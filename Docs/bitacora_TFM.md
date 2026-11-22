# Diario de trabajo del TFM

## Información general

- Proyecto: Clasificación de radiografías de miembro superior
- Conjunto de datos: MURA v1.1
- Objetivo: Clasificar las imágenes o estudios como normales o patológicos
- Fecha de inicio del registro: 2026-10-06

## Convenciones

- `negative`: normal
- `positive`: patológica
- `checked=0`: tamaño y MD5 correctos
- `checked=1`: discrepancia de tamaño
- `checked=2`: discrepancia de MD5
- `checked=3`: archivo ausente o ilegible

## Registro de actividades

### 2026-10-06 — Verificación de integridad

#### Objetivo

Comprobar que los archivos descargados coinciden con la información proporcionada en `mura_v1_1.csv`.

#### Procedimiento

Para cada entrada del CSV:

1. Se localizó el archivo usando la ruta relativa de `file_name`.
2. Se comparó su tamaño con la columna `size`.
3. Solo si el tamaño coincidía, se calculó el MD5.
4. El MD5 binario se codificó en Base64.
5. Se comparó con la columna `md5_hash`.
6. Se añadió la columna `checked`.

#### Comando utilizado

```bash
./check_mura.sh "./MURA-v1.1_files" \
  < mura_v1_1.csv \
  > mura_v1_1_checked.csv
```

#### Resultado

- Entradas comprobadas: 40.013
- `checked=0`: 40.013
- `checked=1`: 0
- `checked=2`: 0
- `checked=3`: 0

#### Conclusión

Todos los archivos comprobados coinciden tanto en tamaño como en MD5 con los valores proporcionados en el CSV. No se detectaron discrepancias de integridad.

#### Archivos generados

- `mura_v1_1_checked.csv`
- `check_mura.sh`
- `launch_integrity_test.sh` en el directorio Data, que ejecuta el anterior y genera fichero de verificación en la carpeta de Resultados

Hito H2 completado: dataset local verificado.
Se comprobaron 40.013 archivos. Todos coincidieron en tamaño y MD5 con los valores proporcionados. El conjunto está listo para la auditoría descriptiva.

### 2026-10-17 — Inicio de la auditoría descriptiva

#### Objetivo

Caracterizar la composición del conjunto MURA v1.1 antes de construir el pipeline de lectura, preprocesamiento y generación de lotes. La auditoría utilizará el estudio como unidad de análisis principal y la imagen como unidad complementaria.

#### Procedimiento

Se ha iniciado el desarrollo de un script en Python, `audit_descriptive.py`, ubicado en el directorio `Scripts`. El script leerá los ficheros `train_image_paths.csv` y `valid_image_paths.csv` y generará, por consola, resúmenes descriptivos por partición y región anatómica.

#### Corrección del formato de entrada

Durante la primera ejecución se detectó que los ficheros de rutas no contienen seis campos separados por comas, sino una ruta relativa completa por línea:

```text
MURA-v1.1/<partición>/<región>/<paciente>/<estudio_etiqueta>/<imagen>.png
```

Por ejemplo:

```text
MURA-v1.1/train/XR_SHOULDER/patient00001/study1_positive/image1.png
```

Por ello, el script se ha corregido para leer cada línea como una ruta, dividirla por el separador `/` y asignar sus seis componentes a las variables `dataset`, `partition`, `region`, `patient_id`, `study_label` e `image_name`.

#### Variables derivadas

- `study_id`: identificador del estudio, obtenido eliminando el sufijo `_positive` o `_negative` de `study_label`.
- `label`: etiqueta binaria, con `negative = 0` (normal) y `positive = 1` (patológica).

#### Comprobaciones previstas

- Número de imágenes, estudios y pacientes por partición y región anatómica.
- Número y proporción de estudios negativos y positivos.
- Número y proporción de imágenes negativas y positivas.
- Consistencia de la etiqueta dentro de cada estudio.
- Solapamiento de pacientes y estudios entre las particiones train y valid.

#### Estado

Auditoría descriptiva en curso. Pendiente de ejecutar el script corregido y revisar los resultados antes de avanzar hacia el hito H3.

#### Resultados de la auditoría descriptiva

Tras corregir el identificador de estudio, la auditoría identificó 40.005 imágenes, 14.656 estudios y 11.967 pacientes. No se detectaron pacientes ni estudios compartidos entre las particiones train y valid.

La proporción de estudios patológicos varía sustancialmente por región anatómica. En train, la menor proporción se observa en mano (25,82 %) y la mayor en hombro (51,65 %). Estos resultados justifican mantener la evaluación global y por región en las siguientes fases del proyecto.

Persiste una diferencia de 8 entradas entre el número de rutas incluidas en los ficheros train y valid (40.005) y el número de entradas comprobadas durante la verificación de integridad (40.013). Se procederá a comparar ambas fuentes de rutas para identificar las entradas no coincidentes antes de cerrar la auditoría descriptiva.

#### Resolución de la diferencia entre el inventario y los listados de imágenes

Tras normalizar el prefijo `MURA-v1.1/` de las rutas, se comparó el
inventario verificado con los listados `train_image_paths.csv` y
`valid_image_paths.csv`.

Resultados:

- Rutas únicas en el inventario verificado: 40.013.
- Rutas de imágenes en train y valid: 40.005.
- Rutas duplicadas en los listados de imágenes: 0.
- Rutas de los listados ausentes del inventario: 0.
- Entradas del inventario no incluidas en los listados de imágenes: 8.

Las ocho entradas adicionales corresponden a cuatro archivos con
prefijo `._` y cuatro ficheros CSV:
`train_image_paths.csv`, `train_labeled_studies.csv`,
`valid_image_paths.csv` y `valid_labeled_studies.csv`.

La diferencia queda explicada: H2 verificó 40.013 archivos del
inventario, mientras que la auditoría descriptiva utiliza 40.005
imágenes referenciadas en las particiones train y valid.
No se detectaron imágenes referenciadas ausentes del inventario.
No se modificaron ni eliminaron los archivos originales.

### 2026-10-17 — Comprobación de legibilidad y cierre de T3

#### Objetivo

Completar T3, «Comprobar la legibilidad y estructura de los archivos»,
mediante la verificación y decodificación de todas las imágenes
referenciadas en los listados train y valid.

#### Procedimiento

Se ejecutó el script `check_image_readability.py`, ubicado en `Scripts`.

Para cada imagen incluida en `train_image_paths.csv` y
`valid_image_paths.csv`:

1. Se reconstruyó su ruta dentro de `Data/MURA-v1.1_files`.
2. Se verificó el archivo mediante `Image.verify()` de Pillow.
3. Se volvió a abrir y se forzó la decodificación de sus píxeles
   mediante `Image.load()`.
4. Se comprobó que la anchura y la altura fueran mayores que cero.

La aceptación de imágenes truncadas permaneció desactivada.
No se modificaron los archivos originales.

#### Resultados

- Imágenes comprobadas: 40.005.
- Imágenes legibles: 40.005.
- Imágenes con error: 0.

#### Conclusión

Todas las imágenes referenciadas en las particiones train y valid
superaron la verificación y decodificación con Pillow.

Junto con la comprobación previa de la estructura de las rutas,
este resultado permite dar por completada T3.

La comprobación acredita la legibilidad técnica de los archivos;
no evalúa la calidad visual de las imágenes ni la corrección de
sus etiquetas.

### 2026-10-17 — Generación de metadatos y cierre de T4

#### Objetivo

Completar T4, «Generar los metadatos del conjunto», creando tablas
reutilizables por imagen y por estudio a partir de los listados
train y valid.

#### Procedimiento

Se preparó el script `generate_metadata.py`, ubicado en `Scripts`,
para leer los ficheros `train_image_paths.csv` y
`valid_image_paths.csv` de `Data/MURA-v1.1_files`.

El script deriva las variables desde las rutas y organiza la
información en dos tablas relacionadas mediante `study_id`.

El identificador de estudio combina paciente, región anatómica y
número de estudio, sin incluir la etiqueta ni la partición.

#### Productos de T4

- `Results/metadata_images.csv`: metadatos por imagen.
- `Results/metadata_studies.csv`: metadatos por estudio.

La tabla de imágenes contiene las columnas:

- `partition`
- `region`
- `patient_id`
- `study_id`
- `study_label`
- `label`
- `image_name`
- `image_path`

La tabla de estudios contiene las columnas:

- `partition`
- `region`
- `patient_id`
- `study_id`
- `study_label`
- `label`
- `n_images`

Las rutas de las imágenes son relativas a
`Data/MURA-v1.1_files`, evitando referencias absolutas dependientes
del usuario o del enlace simbólico de Escritorio.

Los recuentos de referencia son 40.005 imágenes y 14.656 estudios.

#### Validaciones incorporadas

El script incluye comprobaciones previas a la exportación:

- Estructura de las rutas y correspondencia de la partición.
- Formato de las etiquetas.
- Ausencia de valores nulos y campos vacíos.
- Ausencia de rutas de imagen duplicadas.
- Consistencia de los atributos dentro de cada estudio.
- Correspondencia entre imágenes y estudios.
- Concordancia de los recuentos por partición con la auditoría.
- Suma de imágenes por estudio igual al número total de imágenes.
- Concordancia de los recuentos de imágenes entre ambas tablas,
  agrupados por partición, región y etiqueta.


### 2026-10-17 — Actualización del informe de auditoría

#### Objetivo

Consolidar la documentación de la auditoría descriptiva, la
comprobación de legibilidad y la generación de metadatos.

#### Actualización realizada

Se actualizó el informe Markdown para incorporar:

- El cierre de T3 tras comprobar la legibilidad de las 40.005
  imágenes, sin errores.
- La estructura de las tablas de metadatos por imagen y estudio.
- Las validaciones incorporadas en el script de generación.
- La decisión de omitir la verificación posterior de escritura.
- El cierre de T4.
- Las limitaciones de las comprobaciones realizadas.

Se conservaron los resultados descriptivos y la conciliación
de las ocho entradas adicionales del inventario.

#### Estado

Informe actualizado con T3 y T4 cerradas.

La prueba técnica del entorno, el preprocesamiento y la generación
de lotes no se consideran completados por estas tareas.

#### Conclusión

Se generaron las tablas de metadatos por imagen y por estudio,
con las validaciones de coherencia incorporadas en el script.

T4 completada: metadatos estructurados y exportados a
`Results/metadata_images.csv` y `Results/metadata_studies.csv`.

No se modificaron los ficheros originales del conjunto.

