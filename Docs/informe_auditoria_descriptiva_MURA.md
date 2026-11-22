# Informe de auditoría descriptiva, legibilidad y metadatos de MURA v1.1

- Fecha de actualización: 2026-10-17.
- Proyecto: TFM de Bioinformática y Bioestadística.
- Alcance: siete regiones anatómicas del miembro superior.
- Estado: auditoría descriptiva y conciliación completadas; T3 y T4 cerradas.

## 1. Objetivo

Caracterizar el conjunto local y generar metadatos reutilizables antes del desarrollo del pipeline de preprocesamiento y generación de lotes. La clasificación objetivo es binaria: `negative = 0` (normal) y `positive = 1` (patológica), según las etiquetas del conjunto. El trabajo no se plantea como detección específica de fracturas ni como sistema de diagnóstico médico.

El estudio es la unidad principal de análisis y la imagen, la complementaria. La clase de cada imagen procede de la etiqueta de su estudio, no de una anotación independiente de cada imagen.

## 2. Fuentes, estructura y procedimiento

### 2.1. Fuentes y scripts

- `mura_v1_1.csv`: inventario con `file_id`, `file_name`, `size`, `added_at` y `md5_hash`.
- `mura_v1_1_checked.csv`: resultado de integridad.
- `train_image_paths.csv` y `valid_image_paths.csv`: listados de imágenes.
- `audit_descriptive.py`: resúmenes por estudio e imagen.
- `compare_route_sources.py`: conciliación de rutas.
- `check_image_readability.py`: comprobación de legibilidad.
- `generate_metadata.py`: generación de las tablas de T4.

Los listados se ubican en `Data/MURA-v1.1_files/`, los scripts en `Scripts/` y los metadatos en `Results/`. Los scripts calculan las rutas desde su propia ubicación mediante `Path(__file__).resolve()`. La ruta de Escritorio utilizada para ejecutarlos es un enlace simbólico al proyecto.

### 2.2. Estructura e identificadores

Los listados contienen una ruta relativa por línea, sin cabecera:

```text
MURA-v1.1/<partición>/<región>/<paciente>/<estudio_etiqueta>/<imagen>.png
```

Se conserva la primera línea. Cada ruta se divide por `/` en seis componentes; se corrigió la suposición inicial de seis campos separados por comas.

El identificador `study_id` combina paciente, región y número de estudio sin etiqueta, por ejemplo `patient00001|XR_SHOULDER|study1`. El número de estudio aislado no es único. La partición no forma parte de este identificador para permitir comprobar solapamientos.

Se utilizó Python con pandas para resumir las rutas. Para conciliar fuentes se eliminó en memoria el prefijo inicial `MURA-v1.1/` de los listados, sin modificar los originales.

## 3. Integridad previa — H2

Se comparó primero el tamaño y, si coincidía, el MD5 codificado en Base64.

| Resultado | Código | Entradas |
|---|---|---|
| Tamaño y MD5 correctos | 0 | 40.013 |
| Tamaño incorrecto | 1 | 0 |
| MD5 incorrecto | 2 | 0 |
| Archivo ausente o ilegible según la comprobación | 3 | 0 |

Las 40.013 entradas son archivos del inventario completo, no exclusivamente imágenes del análisis. La integridad respecto al inventario y la legibilidad se comprobaron por separado.

## 4. Resultados descriptivos

### 4.1. Resumen global

| Partición | Imágenes | Estudios | Pacientes únicos |
|---|---|---|---|
| train | 36.808 | 13.457 | 11.184 |
| valid | 3.197 | 1.199 | 783 |
| Total | 40.005 | 14.656 | 11.967 |

Se pueden sumar pacientes entre particiones porque no hay identificadores compartidos. Los pacientes por región no deben sumarse para obtener el total global: un paciente puede aparecer en varias regiones.

### 4.2. Tabla principal por estudio

La proporción positiva es el número de estudios positivos dividido entre el total del grupo, redondeada a cuatro decimales.

| Partición | Región | Estudios | Pacientes únicos | Negativos | Positivos | Proporción positiva |
|---|---|---|---|---|---|---|
| train | XR_ELBOW | 1754 | 1711 | 1094 | 660 | 0.3763 |
| train | XR_FINGER | 1935 | 1865 | 1280 | 655 | 0.3385 |
| train | XR_FOREARM | 877 | 865 | 590 | 287 | 0.3273 |
| train | XR_HAND | 2018 | 1945 | 1497 | 521 | 0.2582 |
| train | XR_HUMERUS | 592 | 587 | 321 | 271 | 0.4578 |
| train | XR_SHOULDER | 2821 | 2694 | 1364 | 1457 | 0.5165 |
| train | XR_WRIST | 3460 | 3267 | 2134 | 1326 | 0.3832 |
| valid | XR_ELBOW | 158 | 152 | 92 | 66 | 0.4177 |
| valid | XR_FINGER | 175 | 166 | 92 | 83 | 0.4743 |
| valid | XR_FOREARM | 133 | 129 | 69 | 64 | 0.4812 |
| valid | XR_HAND | 167 | 159 | 101 | 66 | 0.3952 |
| valid | XR_HUMERUS | 135 | 132 | 68 | 67 | 0.4963 |
| valid | XR_SHOULDER | 194 | 173 | 99 | 95 | 0.4897 |
| valid | XR_WRIST | 237 | 207 | 140 | 97 | 0.4093 |

La ejecución terminó sin activar el error previsto para estudios con etiquetas inconsistentes dentro de cada partición.

### 4.3. Tabla complementaria por imagen

La proporción positiva es el número de imágenes de estudios positivos dividido entre el total del grupo.

| Partición | Región | Imágenes | De estudios negativos | De estudios positivos | Proporción positiva |
|---|---|---|---|---|---|
| train | XR_ELBOW | 4931 | 2925 | 2006 | 0.4068 |
| train | XR_FINGER | 5106 | 3138 | 1968 | 0.3854 |
| train | XR_FOREARM | 1825 | 1164 | 661 | 0.3622 |
| train | XR_HAND | 5543 | 4059 | 1484 | 0.2677 |
| train | XR_HUMERUS | 1272 | 673 | 599 | 0.4709 |
| train | XR_SHOULDER | 8379 | 4211 | 4168 | 0.4974 |
| train | XR_WRIST | 9752 | 5765 | 3987 | 0.4088 |
| valid | XR_ELBOW | 465 | 235 | 230 | 0.4946 |
| valid | XR_FINGER | 461 | 214 | 247 | 0.5358 |
| valid | XR_FOREARM | 301 | 150 | 151 | 0.5017 |
| valid | XR_HAND | 460 | 271 | 189 | 0.4109 |
| valid | XR_HUMERUS | 288 | 148 | 140 | 0.4861 |
| valid | XR_SHOULDER | 563 | 285 | 278 | 0.4938 |
| valid | XR_WRIST | 659 | 364 | 295 | 0.4476 |

### 4.4. Solapamientos

| Comprobación | Resultado |
|---|---|
| Identificadores de pacientes compartidos train-valid | 0 |
| Identificadores de estudios compartidos train-valid | 0 |

Esta comprobación se limita a los identificadores disponibles. No busca imágenes duplicadas por contenido ni descarta todas las posibles formas de fuga de información.

## 5. Conciliación del inventario y los listados

| Comprobación | Resultado |
|---|---|
| Rutas únicas en el inventario | 40.013 |
| Rutas únicas en train y valid | 40.005 |
| Rutas duplicadas en train y valid | 0 |
| Rutas presentes solo en el inventario | 8 |
| Rutas presentes solo en train o valid | 0 |

Entradas adicionales:

```text
train/XR_WRIST/patient07840/study1_negative/._image1.png
train/XR_WRIST/patient07840/study2_negative/._image1.png
train/XR_WRIST/patient07840/study2_negative/._image2.png
train/XR_WRIST/patient07840/study2_negative/._image3.png
train_image_paths.csv
train_labeled_studies.csv
valid_image_paths.csv
valid_labeled_studies.csv
```

Son cuatro archivos con prefijo `._` y cuatro CSV no incluidos como imágenes en los listados. No se examinó el contenido interno de los archivos `._`, al no ser necesario para conciliar los recuentos.

La diferencia queda explicada. Todas las imágenes referenciadas están en el inventario verificado. No se modificaron ni eliminaron archivos originales.

## 6. Comprobación de legibilidad y cierre de T3

### 6.1. Procedimiento

Para completar T3, «Comprobar la legibilidad y estructura de los archivos», se ejecutó `check_image_readability.py` sobre todas las imágenes referenciadas.

Para cada imagen se reconstruyó su ruta, se ejecutó `Image.verify()` de Pillow, se volvió a abrir y se forzó la decodificación mediante `Image.load()`. Se comprobó que anchura y altura fueran mayores que cero. Se mantuvo `ImageFile.LOAD_TRUNCATED_IMAGES = False`.

Las imágenes se procesaron individualmente sin modificar los originales.

### 6.2. Resultados confirmados

| Resultado | Imágenes |
|---|---|
| Comprobadas | 40.005 |
| Legibles | 40.005 |
| Con error | 0 |

La salida global de ejecución local fue aportada por el estudiante el 2026-10-17. Junto con la comprobación de estructura de rutas, permite dar por completada T3.

La legibilidad con Pillow no equivale a evaluar calidad visual, contenido o etiquetas, ni garantiza compatibilidad con cualquier lector futuro.

## 7. Generación de metadatos y cierre de T4

### 7.1. Objetivo y productos

T4, «Generar los metadatos del conjunto», organiza la información derivada de los listados en dos tablas reutilizables mediante `generate_metadata.py`. No requiere abrir de nuevo las imágenes ni repetir las comprobaciones de T2 o T3.

Los archivos de salida son `Results/metadata_images.csv` y `Results/metadata_studies.csv`, con cabecera, codificación UTF-8 y sin índice de pandas. Las ejecuciones posteriores del script sobrescriben estos archivos de salida, no los originales.

### 7.2. Metadatos por imagen

Una fila por imagen; el conjunto de referencia contiene 40.005 imágenes.

| Columna | Descripción |
|---|---|
| `partition` | train o valid |
| `region` | Región anatómica |
| `patient_id` | Identificador del paciente |
| `study_id` | Identificador compuesto del estudio |
| `study_label` | Directorio original del estudio, por ejemplo `study1_positive` |
| `label` | 0 normal; 1 patológica |
| `image_name` | Nombre de imagen |
| `image_path` | Ruta relativa a `Data/MURA-v1.1_files/` |

Ejemplo de ruta:

```text
train/XR_SHOULDER/patient00001/study1_positive/image1.png
```

No se almacenan rutas absolutas dependientes del usuario o del enlace de Escritorio.

### 7.3. Metadatos por estudio

Una fila por estudio; el conjunto de referencia contiene 14.656 estudios.

| Columna | Descripción |
|---|---|
| `partition` | train o valid |
| `region` | Región anatómica |
| `patient_id` | Identificador del paciente |
| `study_id` | Clave de relación con la tabla de imágenes |
| `study_label` | Directorio original del estudio |
| `label` | 0 normal; 1 patológica |
| `n_images` | Número de imágenes del estudio |

### 7.4. Validaciones incluidas en el script

Antes de exportar, el código incluye comprobaciones de:

- Seis componentes no vacíos por ruta y prefijo esperado.
- Correspondencia entre partición y listado de origen.
- Formato de etiqueta válido y codificación binaria.
- Ausencia de valores nulos y campos vacíos.
- Ausencia de rutas de imagen duplicadas y estudios duplicados en su tabla.
- Consistencia de partición, región, paciente, directorio y etiqueta por estudio.
- Correspondencia de imágenes y estudios y número positivo de imágenes por estudio.
- Suma de `n_images` igual al total de imágenes.
- Recuentos esperados por partición: 36.808 imágenes y 13.457 estudios en train; 3.197 imágenes y 1.199 estudios en valid.
- Concordancia de recuentos de imágenes por partición, región y etiqueta entre las dos tablas.

Estas comprobaciones operan sobre las tablas en memoria antes de su escritura. La última contrasta las dos tablas generadas; no equivale a una comparación independiente con cada celda histórica de la auditoría.

### 7.5. Decisión sobre verificación de escritura y estado

Se decide omitir la comprobación adicional de relectura y comparación posterior de los CSV. No se declara realizada ni superada esa prueba. Se mantiene la validación previa incorporada al script.

El estudiante da por cerrada T4 el 2026-10-17. Este cierre se registra conforme a su confirmación, sin presentar una salida de consola de generación o una verificación independiente de los archivos que no se ha aportado en la conversación.

No se incorporan dimensiones, canales o estadísticas de intensidad en esta versión; la legibilidad queda documentada en T3, sin añadir una columna constante a los metadatos.

## 8. Interpretación para el proyecto

- Las siete regiones están representadas en ambas particiones, con tamaños distintos. En train, muñeca aporta 3.460 estudios y húmero 592.
- La proporción de estudios positivos en train varía del 25,82 % en mano al 51,65 % en hombro.
- Las proporciones difieren entre particiones: en dedo son 33,85 % en train y 47,43 % en valid.
- Las proporciones por imagen y estudio describen unidades distintas y no son intercambiables.
- Se mantiene la evaluación global y por región; la auditoría no determina la ponderación de clases, el muestreo ni la arquitectura.
- T3 acredita la decodificación con Pillow, no la adecuación de un preprocesamiento concreto.
- Los metadatos de T4 proporcionan identificadores y rutas reutilizables para el pipeline y la asociación de imágenes con estudios.

## 9. Alcance y limitaciones

El informe se basa en las salidas locales aportadas y en las decisiones de cierre comunicadas durante el proyecto. No incorpora una nueva ejecución independiente sobre el conjunto original ni una inspección independiente de los CSV exportados de T4. No se realizó la verificación posterior de escritura, por decisión explícita.

Quedan fuera de este trabajo inicial: caracterización sistemática de dimensiones, canales e intensidades; inspección visual sistemática; búsqueda de duplicados por contenido; distribución detallada de imágenes por estudio o estudios por paciente; contraste con los CSV de estudios etiquetados; y entrenamiento o evaluación predictiva.

## 10. Conclusión y continuación

La auditoría descriptiva identifica 40.005 imágenes, agrupadas en
14.656 estudios y correspondientes a 11.967 pacientes. Las siete
regiones anatómicas están representadas en las particiones train
y valid.

No se detectaron rutas duplicadas en los listados ni identificadores
de pacientes o estudios compartidos entre ambas particiones.
La diferencia entre las 40.013 entradas del inventario verificado
y las 40.005 imágenes del análisis queda explicada por cuatro
archivos con prefijo `._` y cuatro ficheros CSV.

T3, «Comprobar la legibilidad y estructura de los archivos», está
completada: se comprobó la estructura de las rutas y las 40.005
imágenes superaron la verificación y decodificación con Pillow,
sin errores.

T4, «Generar los metadatos del conjunto», está completada: se
generaron y exportaron las tablas `metadata_images.csv` y
`metadata_studies.csv` en `Results`, con las validaciones de
coherencia incorporadas en el script.

Los resultados muestran diferencias en el volumen de datos y en
la proporción de estudios positivos entre regiones y particiones.
Estas diferencias se tendrán en cuenta al diseñar el entrenamiento
y al interpretar la evaluación global y por región anatómica.

La continuación del proyecto corresponde a T6, «Realizar una prueba
técnica en R y Python», y T7, «Seleccionar el entorno de desarrollo».
La utilización de Python para la auditoría y los metadatos no
equivale, por sí sola, a completar la prueba técnica del entorno de
entrenamiento. Posteriormente se avanzará hacia H3, con la
construcción y prueba del pipeline de lectura, preprocesamiento y
generación de lotes.
