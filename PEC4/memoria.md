+--------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------+
| Clasificación automática de radiografías de miembro superior como normales o patológicas mediante aprendizaje profundo: desarrollo de un modelo de cribado de normalidad radiológica    |
+-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|                                                                                                                                                                                         |
+--------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------+
|                                                                                            | Francisco González Moncayo López                                                           |
|                                                                                            |                                                                                            |
|                                                                                            | MU Bioinf. y Bioest.                                                                       |
|                                                                                            |                                                                                            |
|                                                                                            | Área de trabajo final                                                                      |
|                                                                                            |                                                                                            |
|                                                                                            | Nombre Tutor/a de TF                                                                       |
|                                                                                            |                                                                                            |
|                                                                                            | Antonio Sarasa Cabezuelo                                                                   |
|                                                                                            |                                                                                            |
|                                                                                            | Profesor/a responsable de la asignatura                                                    |
|                                                                                            |                                                                                            |
|                                                                                            | Agnès Pérez                                                                                |
|                                                                                            |                                                                                            |
|                                                                                            | Fecha Entrega                                                                              |
|                                                                                            |                                                                                            |
|                                                                                            | 30/11/2026                                                                                 |
+--------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------+

![](media/image3.png){width="0.9194444444444444in" height="0.325in"}\
Esta obra está sujeta a una licencia de Reconocimiento-NoComercial-SinObraDerivada [3.0 España de Creative Commons](http://creativecommons.org/licenses/by-nc-nd/3.0/es/)

FICHA DEL TRABAJO FINAL

+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Título del trabajo:                                                                                                                                                                                                                                                                                   | Clasificación automática de radiografías de miembro superior como normales o patológicas mediante aprendizaje profundo: desarrollo de un modelo de cribado de normalidad radiológica                                                                                                                  |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Nombre del autor:                                                                                                                                                                                                                                                                                     | Francisco González Moncayo López                                                                                                                                                                                                                                                                      |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Nombre del director/a:                                                                                                                                                                                                                                                                                | Antonio Sarasa Cabezuelo                                                                                                                                                                                                                                                                              |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Nombre del PRA:                                                                                                                                                                                                                                                                                       | Agnès Pérez Millán                                                                                                                                                                                                                                                                                    |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Fecha de entrega (mm/aaaa):                                                                                                                                                                                                                                                                           |                                                                                                                                                                                                                                                                                                       |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Titulación o programa:                                                                                                                                                                                                                                                                                | Máster en Bioinformática y Bioestadística                                                                                                                                                                                                                                                             |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Área del Trabajo Final:                                                                                                                                                                                                                                                                               | Bioinformática estadística y aprendizaje automático                                                                                                                                                                                                                                                   |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Idioma del trabajo:                                                                                                                                                                                                                                                                                   | Castellano                                                                                                                                                                                                                                                                                            |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Palabras clave                                                                                                                                                                                                                                                                                        | Radiografías musculoesqueléticas, aprendizaje profundo, cribado radiológico                                                                                                                                                                                                                           |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Resumen del Trabajo                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Las técnicas de aprendizaje automático y aprendizaje profundo se utilizan cada vez más en el análisis automatizado de imágenes médicas. En este trabajo se desarrollará y evaluará un flujo reproducible para la clasificación binaria de radiografías de miembro superior como normales o patológicas. El conjunto de datos utilizado contiene radiografías distribuidas en siete regiones anatómicas y proporciona particiones de entrenamiento y validación.                                                                                                                                               |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| La etiqueta patológica se interpreta como la presencia de cualquier anomalía radiológica y no como un diagnóstico de una enfermedad concreta. Por ello, el trabajo no pretende identificar fracturas, artrosis, material de osteosíntesis ni ninguna otra patología específica. Su finalidad es estudiar la capacidad de distintos modelos para reconocer patrones asociados a la normalidad radiológica y explorar su posible utilidad como herramienta preliminar de cribado, orientada a identificar estudios con alta probabilidad de ser normales.                                                       |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| El desarrollo incluirá la verificación de la integridad de los archivos mediante sumas MD5, la caracterización del conjunto de datos, el preprocesamiento y aumento de imágenes, el entrenamiento de modelos de clasificación y la evaluación de su rendimiento. Se comparará un modelo de referencia con al menos un modelo basado en transferencia de aprendizaje. Los resultados se analizarán globalmente y, cuando sea posible, de forma diferenciada por región anatómica y por estudio radiográfico.                                                                                                   |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| La evaluación se realizará mediante métricas adecuadas para clasificación médica, entre ellas sensibilidad, especificidad, valor predictivo negativo, AUROC, área bajo la curva precisión-recall, F1 y balanced accuracy. Se prestará especial atención a la selección del punto de corte, priorizando una alta sensibilidad para patología y un valor predictivo negativo elevado. El trabajo se plantea como un estudio experimental de apoyo al cribado radiológico; no constituye una herramienta de diagnóstico clínico ni sustituye la valoración profesional.                                          |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **Nota:** este resumen es provisional y deberá actualizarse cuando se completen los experimentos y se disponga de los resultados definitivos.                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Abstract                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Machine learning and deep learning techniques are increasingly used for the automated analysis of medical images. This work will develop and evaluate a reproducible pipeline for the binary classification of upper-limb radiographs as normal or pathological. The dataset contains radiographs from seven anatomical regions and provides training and validation partitions.                                                                                                                                                                                                                              |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| The pathological label is interpreted as the presence of any radiographic abnormality, rather than as a diagnosis of a specific disease. Therefore, this work does not aim to identify fractures, osteoarthritis, fixation hardware, or any other specific condition. Instead, it seeks to assess the ability of different models to recognise patterns associated with radiographic normality and to explore their potential use as a preliminary screening tool for identifying studies with a high probability of being normal.                                                                            |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| The development will include file integrity verification using MD5 checksums, dataset characterisation, image preprocessing and augmentation, classification model training, and performance evaluation. A baseline model will be compared with at least one transfer-learning-based model. Results will be analysed globally and, where possible, separately by anatomical region and radiographic study.                                                                                                                                                                                                    |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| Evaluation will use metrics appropriate for medical classification tasks, including sensitivity, specificity, negative predictive value, AUROC, area under the precision-recall curve, F1-score and balanced accuracy. Particular attention will be paid to threshold selection, prioritising high sensitivity for pathology and a high negative predictive value. This work does not aim to develop a medical diagnostic system or to replace the assessment of healthcare professionals; rather, it aims to evaluate experimentally the potential of these models as support for radiographic screening.    |
|                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **Note:** this abstract is provisional and must be updated once the experiments have been completed and the final results are available.                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

# Índice {#índice .TOC-Heading}

[Lista de figuras 8](#__RefHeading___Toc6306_3540282597)

[1. Introducción 1](#introducción)

[1.1 Contexto y justificación del trabajo 1](#contexto-y-justificación-del-trabajo)

[1.2 Objetivos del trabajo 1](#objetivos-del-trabajo)

1.2.1 Objetivo general 1

[1.2.2 Objetivos específicos 1](#objetivos-específicos)

[1.3 Impacto en sostenibilidad, etica y diversidad 2](#impacto-en-sostenibilidad-etica-y-diversidad)

[1.3.1 Sostenibilidad 2](#sostenibilidad)

[1.3.2 Impacto ético y responsabilidad social 2](#impacto-ético-y-responsabilidad-social)

[1.3.3 Diversidad y derechos 2](#diversidad-y-derechos)

[1.4 Enfoque y método seguido 2](#enfoque-y-método-seguido)

[1.5 Planificación del trabajo 3](#planificación-del-trabajo)

[1.5.1 Recursos 3](#recursos)

[1.5.2 Tareas 3](#tareas)

[1.5.3 Hitos 3](#hitos)

[1.5.4 Riesgos y mitigación 3](#riesgos-y-mitigación)

[1.6 Breve sumario de productos obtenidos 3](#breve-sumario-de-productos-obtenidos)

[1.7 Breve descripción de los otros capítulos de la memoria 4](#breve-descripción-de-los-otros-capítulos-de-la-memoria)

[1.8 Declaración sobre el uso de inteligencia artificial generativa 4](#declaración-sobre-el-uso-de-inteligencia-artificial-generativa)

[2. Estado del arte 5](#estado-del-arte)

[2.1 Inteligencia artificial en el análisis de imágenes médicas 5](#inteligencia-artificial-en-el-análisis-de-imágenes-médicas)

[2.2 Radiografías musculoesqueléticas 5](#radiografías-musculoesqueléticas)

[2.3 Clasificación binaria de radiografías 6](#clasificación-binaria-de-radiografías)

[2.4 Aprendizaje profundo y redes convolucionales 6](#aprendizaje-profundo-y-redes-convolucionales)

[2.5 Transferencia de aprendizaje 7](#transferencia-de-aprendizaje)

[2.6 Evaluación de modelos de clasificación médica 7](#evaluación-de-modelos-de-clasificación-médica)

[2.7 Cribado radiológico y valor predictivo negativo 8](#cribado-radiológico-y-valor-predictivo-negativo)

[2.8 Evaluación por imagen y por estudio 9](#evaluación-por-imagen-y-por-estudio)

[2.9 Desequilibrio de clases y calibración 9](#desequilibrio-de-clases-y-calibración)

[2.10 Sesgos, reproducibilidad y validación 10](#sesgos-reproducibilidad-y-validación)

[2.11 Trabajos relacionados 10](#trabajos-relacionados)

[2.12 Justificación del enfoque propuesto 11](#justificación-del-enfoque-propuesto)

[2.13 Pregunta de investigación e hipótesis 12](#pregunta-de-investigación-e-hipótesis)

[3. Materiales y métodos 13](#materiales-y-métodos)

[3.1. Conjunto de datos 13](#conjunto-de-datos)

[3.2. Verificación de integridad 13](#verificación-de-integridad)

[3.3. Auditoría técnica 14](#auditoría-técnica)

[3.4. Partición de los datos 15](#partición-de-los-datos)

[3.5 Preprocesamiento de imágenes 17](#preprocesamiento-de-imágenes)

[3.6 Aumento de datos 17](#aumento-de-datos)

[3.7 Modelos 18](#modelos)

[3.7.1 Modelo de referencia 18](#modelo-de-referencia)

[3.7.2 Modelos basados en transferencia de aprendizaje 18](#modelos-basados-en-transferencia-de-aprendizaje)

[3.8 Entrenamiento 19](#entrenamiento)

[3.9 Evaluación 20](#evaluación)

[3.10 Selección del umbral de decisión 21](#selección-del-umbral-de-decisión)

[3.11 Evaluación por imagen y por estudio 22](#evaluación-por-imagen-y-por-estudio-1)

[3.12 Análisis de errores 24](#análisis-de-errores)

[3.13 Reproducibilidad 26](#reproducibilidad)

[3.14 Herramientas y tecnologías 27](#herramientas-y-tecnologías)

[4. Resultados 28](#resultados)

[4.1 Verificación de integridad del conjunto de datos 28](#verificación-de-integridad-del-conjunto-de-datos)

[4.2 Conciliación del inventario y de los listados de imágenes 28](#conciliación-del-inventario-y-de-los-listados-de-imágenes)

[4.3 Legibilidad de las imágenes 28](#legibilidad-de-las-imágenes)

[4.4 Metadatos generados 29](#metadatos-generados)

[4.5 Distribución global por partición y etiqueta 29](#distribución-global-por-partición-y-etiqueta)

[4.6 Distribución de estudios por región anatómica 30](#distribución-de-estudios-por-región-anatómica)

[4.7 Distribución de etiquetas por región anatómica 31](#distribución-de-etiquetas-por-región-anatómica)

[4.7.1 Conjunto de entrenamiento 31](#conjunto-de-entrenamiento)

[4.7.2 Conjunto de validación 32](#conjunto-de-validación)

[4.8 Comparación de la proporción de estudios patológicos entre particiones 33](#comparación-de-la-proporción-de-estudios-patológicos-entre-particiones)

[4.9 Análisis complementario por imagen 33](#análisis-complementario-por-imagen)

[4.9.1 Dimensiones, relación de aspecto y canales de las imágenes 33](#dimensiones-relación-de-aspecto-y-canales-de-las-imágenes)

[4.10 Resultados de modelos 34](#resultados-de-modelos)

[5. Discusión 35](#discusión)

[5.1 Alcance de la discusión 35](#alcance-de-la-discusión)

[5.2 Calidad e integridad del conjunto de datos 35](#calidad-e-integridad-del-conjunto-de-datos)

[5.3 Composición del conjunto de datos 36](#composición-del-conjunto-de-datos)

[5.4 Diferencias entre particiones 36](#diferencias-entre-particiones)

[5.5 Implicaciones para el entrenamiento 37](#implicaciones-para-el-entrenamiento)

[5.6 Enfoque de cribado y valor predictivo negativo 37](#enfoque-de-cribado-y-valor-predictivo-negativo)

[5.7 Limitaciones 38](#limitaciones)

[5.8 Próximos pasos 39](#trabajo-pendiente)

[6. Conclusiones y trabajos futuros 40](#conclusiones-y-trabajos-futuros)

[6.1. Conclusiones 40](#conclusiones)

[6.2. Líneas de futuro 40](#líneas-de-futuro)

[6.3. Seguimiento de la planificación 41](#seguimiento-de-la-planificación)

[7. Glosario 41](#glosario)

[8. Bibliografía 42](#bibliografía)

[9. Anexos 43](#anexos)

[Anexo 1. Repositorio de código 43](#anexo-1.-repositorio-de-código)

[Anexo 2. Configuración del entorno 44](#anexo-2.-configuración-del-entorno)

[Anexo 3. Hiperparámetros y configuración de entrenamiento 44](#anexo-3.-hiperparámetros-y-configuración-de-entrenamiento)

[Anexo 4. Resultados complementarios 44](#anexo-4.-resultados-complementarios)

# 

#  Índice de figuras {#índice-de-figuras .TOC-Heading}

[Figura 1: Curvas ROC y precisión-recall de la CNN sencilla en test_final. 23](#Figura!1|sequence)

[Figura 2: Figura 1: Curvas ROC y precisión-recall de la CNN sencilla en val_internal. 23](#Figura!0|sequence)

[Figura 3: Curvas ROC y precisión-recall de la CNN sencilla en test_final. 23](#Figura!2|sequence)

[Figura 4: Curvas ROC y precisión-recall de DenseNet-169 en val_internal. 24](#Figura!3|sequence)

[Figura 5: Curvas ROC y precisión-recall de DenseNet-169 en test_final. 24](#Figura!4|sequence)

[Figura 6: Matriz de confusión DENSENET169 26](#Figura!5|sequence)

[Figura 7: Matriz de confusión CNN simple 26](#Figura!6|sequence)

[Figura 8: Porcentaje de estudios de cada región anatómica sobre el total de estudios de su partición, comparando los conjuntos de entrenamiento y validación. Elaboración propia a partir de metadata_studies.csv. 31](#Figura!7|sequence)

[Figura 9: Porcentaje de estudios patológicos dentro de cada región anatómica y partición. La etiqueta positiva indica la presencia de cualquier anomalía radiológica y no un diagnóstico de una patología concreta. Elaboración propia a partir de metadata_studies.csv. 32](#Figura!8|sequence)

# Índice de tablas {#índice-de-tablas .TOC-Heading}

[Tabla 1: Trabajos y recursos de relevancia para el proyecto 11](#Tabla!8|sequence)

[Tabla 2: Resultados tras la verificación 17](#Tabla!9|sequence)

[Tabla 3: Comparación de estrategias de agregación por estudio en val_internal. La media de las probabilidades de las imágenes de cada estudio obtuvo mejores resultados que el máximo en AUROC y AUPRC para ambos modelos. 21](#Tabla!0|sequence)

[Tabla 4: Umbrales de decisión seleccionados en val_internal y métricas asociadas. El umbral se eligió priorizando una sensibilidad igual o superior al 95% y, entre los umbrales que cumplían ese criterio, la mayor especificidad. 22](#Tabla!1|sequence)

[Tabla 5: Métricas globales por estudio en val_internal y test_final. La probabilidad de cada estudio se obtuvo como la media de las probabilidades de sus imágenes. 22](#Tabla!2|sequence)

[Tabla 6: Intervalos de confianza bootstrap del 95% para AUROC y AUPRC por estudio. Se realizaron 2.000 remuestreos por estudio, con reemplazo. 23](#Tabla!3|sequence)

[Tabla 7: Matrices de confusión por estudio en test_final. Los umbrales aplicados fueron 0,140 para la CNN sencilla y 0,032 para DenseNet-169. 25](#Tabla!4|sequence)

[Tabla 8: Resumen de falsos negativos en test_final. Se incluyen los falsos negativos obtenidos por cada modelo y la probabilidad media asignada a los estudios incorrectamente clasificados como normales. 26](#Tabla!5|sequence)

[Tabla 9: Componentes tecnológicos 27](#Tabla!10|sequence)

[Tabla 10: Resultados de la verificación de integridad 28](#Tabla!11|sequence)

[Tabla 11: Verificación de rutas 28](#Tabla!12|sequence)

[Tabla 12: Legibilidad de imágenes 29](#Tabla!13|sequence)

[Tabla 13: Composición de los grupos de entrenamiento y validación 29](#Tabla!14|sequence)

[Tabla 14: Distribución global de estudios por etiqueta 30](#Tabla!15|sequence)

[Tabla 15: Distribución por región anatómica 30](#Tabla!16|sequence)

[Tabla 16: Distribución por region anatomica en conjunto de entrenamiento. 31](#Tabla!17|sequence)

[Tabla 17: Distribución por region anatomica en conjunto de validación. 32](#Tabla!18|sequence)

[Tabla 18: Comparación de la proporción de estudios entre conjuntos. 33](#Tabla!19|sequence)

[Tabla 19: Métricas globales por estudio en val_internal y test_final. La probabilidad de cada estudio se obtuvo como la media de las probabilidades de sus imágenes. 34](#Tabla!6|sequence)

[Tabla 20: Intervalos de confianza bootstrap del 95% para AUROC y AUPRC por estudio. Se realizaron 2.000 remuestreos por estudio, con reemplazo. 35](#Tabla!7|sequence)

# 1. Introducción

### 1.1 Contexto y justificación del trabajo

El análisis de imágenes médicas mediante inteligencia artificial permite apoyar la interpretación de grandes volúmenes de estudios radiológicos. En particular, las radiografías musculoesqueléticas presentan una gran variabilidad anatómica, técnica y clínica, lo que dificulta su revisión sistemática.

Este trabajo aborda la clasificación binaria de radiografías de miembro superior como normales o patológicas. El conjunto de datos utilizado contiene aproximadamente 40.000 imágenes distribuidas en siete regiones anatómicas. La etiqueta patológica no corresponde a una única enfermedad, sino a la presencia de diferentes alteraciones radiológicas.

El proyecto se sitúa en el ámbito de la bioinformática y la bioestadística. Combina el procesamiento de imágenes biomédicas, el análisis estadístico, la evaluación de modelos predictivos y la aplicación de principios de reproducibilidad y control de calidad.

El objetivo es evaluar experimentalmente la capacidad de distintos modelos de aprendizaje automático para clasificar imágenes según las etiquetas disponibles en el conjunto de datos.

### 1.2 Objetivos del trabajo

#### 1.2.1 Objetivo general

Evaluar la capacidad de modelos de aprendizaje automático para clasificar

radiografías de miembro superior como normales o patológicas, utilizando un

protocolo reproducible y una evaluación por imagen y por estudio.

#### 1.2.2 Objetivos específicos

1\. Realizar una auditoría técnica del conjunto de datos MURA.

2\. Diseñar una estrategia de partición que evite la fuga de información entre pacientes.

3\. Desarrollar un pipeline reproducible de preprocesamiento y aumento de datos.

4\. Entrenar y comparar un modelo de referencia y un modelo basado en transferencia de aprendizaje.

5\. Evaluar el rendimiento global y por región anatómica.

6\. Analizar el rendimiento por imagen y por estudio.

7\. Documentar limitaciones, riesgos y condiciones de uso.

### 1.3 Impacto en sostenibilidad, etica y diversidad

#### 1.3.1 Sostenibilidad

El proyecto prioriza el uso eficiente de recursos computacionales. El preprocesamiento se realiza al vuelo, evitando generar copias adicionales de las imágenes. Los entrenamientos se ejecutarán en RunPod, lo que permite ajustar el uso de GPU a las fases necesarias.

#### 1.3.2 Impacto ético y responsabilidad social

El trabajo no constituye una herramienta de diagnóstico clínico. Los resultados deben interpretarse como evidencia experimental sobre la capacidad de clasificación de modelos entrenados con etiquetas disponibles, no como una validación clínica.

La ausencia de validación clínica, la posible presencia de sesgos y las limitaciones del conjunto de datos deben comunicarse de forma explícita.

#### 1.3.3 Diversidad y derechos

El conjunto de datos puede no representar de forma equilibrada a todas las poblaciones, edades, sexos o condiciones clínicas. No se realizarán conclusiones sobre grupos no representados. Se analizarán las diferencias entre regiones anatómicas cuando sea posible y se documentarán las limitaciones derivadas de la falta de información demográfica o clínica.

### 1.4 Enfoque y método seguido

El trabajo se plantea como un estudio de investigación aplicada y comparativa. No se desarrollará una aplicación clínica, sino que se evaluarán diferentes estrategias de clasificación bajo un protocolo reproducible.

Se compararán un modelo de referencia y un modelo basado en transferencia de aprendizaje. La evaluación se realizará por imagen y por estudio, con análisis global y por región anatómica.

El protocolo incluirá auditoría de datos, preprocesamiento, aumento de datos, entrenamiento, evaluación y análisis de errores.

### 1.5 Planificación del trabajo

#### 1.5.1 Recursos

El proyecto utiliza Python, PyTorch, pandas, Pillow, matplotlib y Git.

El entrenamiento se ejecutará en RunPod con GPU.

#### 1.5.2 Tareas

\- Auditoría técnica del conjunto de datos.

\- Diseño de particiones reproducibles.

\- Implementación del pipeline de preprocesamiento.

\- Implementación del aumento de datos.

\- Ejecución de prueba piloto en RunPod.

\- Entrenamiento de modelos.

\- Evaluación por imagen y por estudio.

\- Redacción de resultados, discusión y conclusiones.

#### 1.5.3 Hitos

\- Auditoría cerrada.

\- Preprocesamiento implementado.

\- Prueba piloto en RunPod.

\- Entrenamiento de modelos.

\- Evaluación final.

\- Memoria final.

#### 1.5.4 Riesgos y mitigación

\- Variabilidad técnica de las imágenes: control mediante auditoría.

\- Posible fuga de información: particiones por paciente.

\- Coste computacional: uso de prueba piloto antes del entrenamiento completo.

\- Falta de validación clínica: comunicación explícita de limitaciones.

### 1.6 Breve sumario de productos obtenidos

\- Conjunto de datos verificado respecto a integridad, legibilidad y concordancia con el inventario; auditoría de contenido y búsqueda sistemática de duplicados por contenido pendientes de completar.

\- Particiones reproducibles por paciente, región y etiqueta.

\- Scripts de auditoría técnica.

\- Pipeline de preprocesamiento y aumento de datos.

\- Documentación técnica del proyecto.

\- Memoria final del TFM.

\- Presentación virtual.

### 1.7 Breve descripción de los otros capítulos de la memoria

El capítulo 2 presenta el estado del arte sobre aprendizaje automático aplicado a radiografías musculoesqueléticas, clasificación de imágenes médicas, transferencia de aprendizaje y evaluación de modelos.

El capítulo 3 describe los materiales y métodos utilizados, incluyendo el conjunto de datos, la estrategia de partición, el preprocesamiento, el aumento de datos, los modelos, el entrenamiento, la evaluación y la selección del umbral de decisión orientado a un enfoque de cribado con alta sensibilidad y alto valor predictivo negativo.

El capítulo 4 presenta los resultados obtenidos durante el análisis, incluyendo la caracterización del conjunto, el rendimiento de los modelos y las diferencias entre regiones anatómicas.

El capítulo 5 discute los resultados en relación con los objetivos, el estado del arte, las limitaciones del conjunto, las implicaciones éticas y metodológicas y el enfoque de cribado basado en la sensibilidad, el valor predictivo negativo y la selección del umbral de decisión.

El capítulo 6 recoge las conclusiones, la valoración del cumplimiento de los objetivos y las líneas de trabajo futuro.

El capítulo 7 incluye un glosario de términos y acrónimos.

El capítulo 8 contiene la bibliografía utilizada y citada.

El capítulo 9 incluye los anexos necesarios, como instrucciones de ejecución, configuraciones y salidas complementarias.

### 1.8 Declaración sobre el uso de inteligencia artificial generativa

Se ha utilizado una herramienta de inteligencia artificial generativa conversacional como apoyo en la planificación, estructuración y revisión del trabajo. Su uso se ha limitado a:

\- Explorar alternativas metodológicas.

\- Estructurar objetivos y tareas.

\- Revisar la redacción y coherencia del documento.

\- Apoyar el diseño de scripts de auditoría y preprocesamiento.

\- Revisar la estructura de la memoria.

Todas las decisiones metodológicas, la interpretación de resultados y la validación final del trabajo han sido realizadas por el autor.

# 

# 2. Estado del arte

### 2.1 Inteligencia artificial en el análisis de imágenes médicas

El análisis automatizado de imágenes médicas es una de las áreas de aplicación más relevantes de la inteligencia artificial en el ámbito sanitario. Las técnicas de aprendizaje automático permiten extraer patrones a partir de grandes volúmenes de datos y utilizarlos para tareas de clasificación, detección, segmentación o predicción. En el caso de las imágenes radiológicas, estos métodos pueden apoyar la revisión de estudios, la priorización de casos y la identificación de hallazgos relevantes.\[1\]

En radiología, la inteligencia artificial no se concibe habitualmente como un sustituto del profesional sanitario, sino como una herramienta de apoyo. Los sistemas de triaje y cribado pueden ayudar a organizar la lista de trabajo, priorizar estudios con mayor probabilidad de contener hallazgos relevantes o señalar casos que requieren una revisión más detallada\[2\]. Esta perspectiva es especialmente relevante en contextos con alto volumen de pruebas y tiempos de espera variables.

### 2.2 Radiografías musculoesqueléticas

Las radiografías del sistema musculoesquelético son una herramienta fundamental en la valoración de traumatismos, patología degenerativa, alteraciones postquirúrgicas y otras afecciones del aparato locomotor. Su interpretación depende de factores como la región anatómica explorada, la proyección utilizada, la calidad técnica de la imagen, la presencia de material protésico o quirúrgico y la diversidad de hallazgos que pueden coexistir en un mismo estudio\[3\].

Una característica importante de estos estudios es que la etiqueta "patológica" no equivale necesariamente a un diagnóstico de una enfermedad concreta. Una radiografía puede clasificarse como patológica por la presencia de una fractura, cambios degenerativos, material de osteosíntesis, alteraciones postquirúrgicas u otros hallazgos. Por ello, la clasificación binaria normal/patológica debe interpretarse como una tarea de detección de anomalía radiológica, y no como un diagnóstico diferencial.

Esta heterogeneidad tiene consecuencias metodológicas. Un modelo entrenado con etiquetas binarias aprende a distinguir patrones visuales asociados a la normalidad y a la anormalidad, pero no permite determinar por sí solo la causa de una etiqueta positiva. Esta limitación debe tenerse en cuenta tanto en el diseño experimental como en la interpretación de los resultados.

### 2.3 Clasificación binaria de radiografías

La clasificación binaria de radiografías como normales o anormales es una tarea de referencia en el análisis automatizado de imágenes musculoesqueléticas. El conjunto de datos MURA (*Musculoskeletal Radiographs*) es uno de los recursos más utilizados para esta tarea. Contiene radiografías de extremidad superior correspondientes a siete regiones anatómicas ---hombro, húmero, codo, antebrazo, muñeca, mano y dedos---, etiquetadas por radiólogos como normales o anormales\[3\].

En MURA, la unidad de decisión puede plantearse a nivel de imagen o a nivel de estudio. Dado que un mismo estudio puede incluir varias proyecciones, algunos enfoques agregan las probabilidades obtenidas para cada imagen antes de emitir una predicción final para el estudio. Esta estrategia es relevante porque reproduce mejor el proceso de valoración radiológica, en el que el especialista integra la información de varias proyecciones antes de emitir un informe\[3\].

La tarea de clasificación normal/anormal también se ha estudiado en otros dominios radiológicos. En radiografía de tórax, se han desarrollado sistemas de deep learning capaces de distinguir estudios normales de estudios con algún tipo de anomalía, evaluando su rendimiento en conjuntos externos y analizando su posible utilidad como herramienta de triaje\[4\]. Aunque el dominio anatómico es distinto, estos trabajos son relevantes porque ilustran cómo se evalúa un sistema orientado al cribado y al descarte de patología.

### 2.4 Aprendizaje profundo y redes convolucionales

Las redes neuronales convolucionales (CNN, por sus siglas en inglés) son la familia de modelos más utilizada en el análisis de imágenes médicas. Estas arquitecturas aprenden representaciones jerárquicas de la imagen mediante filtros convolucionales, capas de agrupamiento y funciones de activación no lineales. Las primeras capas capturan patrones locales, como bordes y texturas, mientras que las capas más profundas representan estructuras de mayor complejidad\[5\].

En el contexto de radiografías musculoesqueléticas, las CNN pueden utilizarse para tareas de clasificación binaria, clasificación multiclase, detección de lesiones o segmentación de estructuras anatómicas. Para la tarea abordada en este trabajo, la arquitectura de salida consiste habitualmente en una capa final con una única unidad y una función sigmoide, que proporciona la probabilidad de que la imagen o el estudio sea patológico.

Las CNN presentan ventajas importantes para el análisis de imágenes radiológicas, como la capacidad de aprender representaciones directamente a partir de los píxeles y la posibilidad de transferir conocimiento entre tareas y dominios. Sin embargo, también presentan limitaciones: requieren conjuntos de datos suficientemente grandes, pueden verse afectadas por sesgos en los datos y su rendimiento puede depender de la calidad de las etiquetas y del preprocesamiento\[5\].

### 2.5 Transferencia de aprendizaje

La transferencia de aprendizaje consiste en reutilizar representaciones aprendidas en una tarea previa para resolver una nueva tarea. En visión por computador, esta estrategia suele aplicarse mediante modelos preentrenados en grandes colecciones de imágenes naturales, como ImageNet. El modelo preentrenado se adapta posteriormente al problema de destino mediante el reentrenamiento de la capa final o mediante el ajuste fino de parte de la red\[6\].

Esta estrategia es especialmente útil en imágenes médicas, donde los conjuntos de datos suelen ser más pequeños que los utilizados en visión artificial general y donde el entrenamiento desde cero puede favorecer el sobreajuste. La transferencia de aprendizaje permite partir de representaciones visuales generales ---bordes, texturas, formas y estructuras espaciales--- y adaptarlas a las características específicas de las radiografías \[6\].

Entre las arquitecturas más utilizadas se encuentran ResNet, DenseNet y EfficientNet. ResNet introdujo conexiones residuales que facilitan el entrenamiento de redes profundas\[7\]. DenseNet propone conexiones densas entre capas, favoreciendo la reutilización de características y reduciendo en algunos casos el número de parámetros\[8\]. EfficientNet utiliza un escalado compuesto de profundidad, anchura y resolución para equilibrar rendimiento y coste computacional\[9\].

En el contexto de MURA, el modelo de referencia original utilizó una arquitectura DenseNet-169 con transferencia de aprendizaje y obtuvo un área bajo la curva ROC de 0,929 en la tarea de clasificación normal/anormal\[3\]. Este resultado ha convertido a DenseNet en una arquitectura de referencia frecuente en trabajos posteriores sobre radiografías musculoesqueléticas.

### 2.6 Evaluación de modelos de clasificación médica

La evaluación de un clasificador binario no debe limitarse a la exactitud. En problemas médicos, especialmente cuando las clases están desequilibradas, la exactitud puede resultar engañosa: un modelo que clasificase todos los estudios como normales podría obtener una exactitud alta si la mayoría de los casos fueran normales, pero sería clínicamente inútil.

Por ello, es necesario utilizar métricas que describan el comportamiento del modelo respecto a cada clase. La sensibilidad mide la proporción de casos patológicos correctamente identificados, mientras que la especificidad mide la proporción de casos normales correctamente clasificados. La precisión indica la proporción de predicciones positivas que son correctas, y el F1-score combina precisión y sensibilidad en una única medida\[10\].

La curva ROC representa la relación entre la tasa de verdaderos positivos y la tasa de falsos positivos para distintos umbrales de decisión. El área bajo la curva ROC (AUROC) resume la capacidad discriminativa global del modelo. La curva precisión-recall y su área bajo la curva (AUPRC) son especialmente informativas cuando la clase positiva es minoritaria, ya que centran la evaluación en el comportamiento del modelo frente a los casos patológicos\[10\].

En un problema de cribado, la matriz de confusión también es esencial. Permite identificar los verdaderos positivos, falsos positivos, verdaderos negativos y falsos negativos, y calcular métricas derivadas como el valor predictivo positivo y el valor predictivo negativo\[10\].

### 2.7 Cribado radiológico y valor predictivo negativo

Un sistema de cribado radiológico orientado a la identificación de estudios normales tiene como objetivo señalar aquellos casos con alta probabilidad de no presentar anomalías. En este contexto, la métrica más relevante es el valor predictivo negativo (VPN), que indica la proporción de estudios clasificados como normales que realmente son normales:

$$VPN\text{=}\frac{VN}{VN\text{+}FN}$$

donde $VN$ representa los verdaderos negativos y $FN$ los falsos negativos.

Un $VPN$ alto implica que, entre los estudios que el sistema clasifica como normales, hay una proporción reducida de casos patológicos. Para conseguirlo, es habitual priorizar la sensibilidad, aceptando un aumento de los falsos positivos. En un escenario de cribado, un falso positivo suele poder corregirse mediante la revisión radiológica posterior, mientras que un falso negativo puede retrasar la atención de un estudio patológico. Por ello, el criterio de selección priorizará una alta sensibilidad para patología y un valor predictivo negativo elevado, aceptando un incremento controlado de los falsos positivos \[4\].

El VPN depende no solo del rendimiento intrínseco del modelo, sino también de la prevalencia de patología en la población evaluada. Por esta razón, no es posible interpretar el VPN sin informar de la prevalencia del conjunto de test. Un mismo modelo puede obtener VPN distintos en poblaciones con prevalencias diferentes, incluso manteniendo idénticas sensibilidad y especificidad\[10\].

La selección del umbral de decisión es, por tanto, una decisión metodológica y clínica relevante. En lugar de utilizar automáticamente un umbral de 0,5, debe analizarse la relación entre sensibilidad, especificidad, VPN y número de falsos negativos para distintos valores de corte. En sistemas de cribado, suele priorizarse un punto de operación con alta sensibilidad, siempre que el número de falsos positivos sea gestionable dentro del flujo de trabajo\[4\].

### 2.8 Evaluación por imagen y por estudio

Las radiografías musculoesqueléticas suelen organizarse en estudios que contienen una o varias proyecciones. Por ejemplo, un estudio de muñeca puede incluir una proyección posteroanterior, una lateral y una oblicua. Evaluar cada imagen de forma independiente puede ser útil para analizar el rendimiento del modelo sobre proyecciones individuales, pero no reproduce completamente el proceso clínico de interpretación.

Por esta razón, muchos trabajos distinguen entre evaluación a nivel de imagen y evaluación a nivel de estudio. En la primera, cada radiografía recibe una predicción independiente. En la segunda, las predicciones de las imágenes que componen un estudio se agregan mediante una función de agregación, como la media, el máximo o una combinación ponderada, para obtener una decisión global\[3\].

La evaluación por estudio es especialmente relevante para un sistema de cribado, ya que la unidad de trabajo habitual en radiología es el estudio y no la imagen individual. No obstante, la agregación debe documentarse cuidadosamente, ya que puede modificar las métricas obtenidas y afectar al equilibrio entre sensibilidad y especificidad.

### 2.9 Desequilibrio de clases y calibración

El desequilibrio entre clases es frecuente en conjuntos de datos radiológicos. Si la clase normal es mayoritaria, un modelo puede obtener una exactitud elevada sin ser capaz de identificar adecuadamente los casos patológicos. Por ello, además de las métricas globales, es necesario analizar la matriz de confusión y las métricas por clase\[10\].

Cuando el desequilibrio es importante, pueden aplicarse estrategias como el ponderado de la función de pérdida, el sobremuestreo de la clase minoritaria, el submuestreo de la clase mayoritaria o la modificación del umbral de decisión. Sin embargo, estas técnicas deben emplearse con cautela, ya que pueden mejorar la sensibilidad a costa de aumentar los falsos positivos.

La calibración de las probabilidades es otro aspecto relevante. Un modelo puede tener una buena capacidad discriminativa medida mediante AUROC, pero proporcionar probabilidades mal calibradas. En un sistema de cribado, esto puede dificultar la interpretación del resultado y la selección del umbral. Por ello, además de las métricas de clasificación, puede ser útil analizar la calibración mediante curvas de calibración o métricas como el error de calibración esperado\[11\].

### 2.10 Sesgos, reproducibilidad y validación

Los modelos de aprendizaje automático aplicados a imágenes médicas pueden heredar o amplificar sesgos presentes en los datos. Estos sesgos pueden derivarse de la composición demográfica de la población, del tipo de patologías representadas, de los dispositivos de adquisición, de los protocolos radiológicos o de los criterios utilizados para asignar las etiquetas\[12\].

En el caso de MURA y otros conjuntos públicos, las etiquetas proceden de informes radiológicos y pueden estar sujetas a variabilidad interobservador. Además, la ausencia de información demográfica o clínica detallada limita la posibilidad de evaluar el rendimiento por subgrupos y de detectar posibles diferencias de rendimiento entre poblaciones\[3\].

La reproducibilidad es un requisito esencial en el desarrollo de modelos de inteligencia artificial en salud. Deben documentarse el origen de los datos, las transformaciones aplicadas, la estrategia de partición, las semillas aleatorias, las versiones de software, los hiperparámetros y los criterios de evaluación. La separación adecuada entre entrenamiento, validación y test es especialmente importante para evitar la fuga de información, sobre todo cuando varias imágenes pertenecen al mismo paciente o estudio\[12\].

La validación externa constituye el paso necesario para estimar la generalización del modelo a poblaciones, centros o dispositivos distintos de los utilizados en el entrenamiento. Sin validación externa, los resultados deben interpretarse como evidencia preliminar sobre el conjunto de datos analizado y no como una demostración de utilidad clínica generalizable\[12\].

### 2.11 Trabajos relacionados

La literatura sobre análisis automatizado de radiografías musculoesqueléticas incluye tanto enfoques de clasificación binaria como sistemas de detección y localización de hallazgos específicos.

El trabajo original de MURA estableció una tarea de clasificación normal/anormal en radiografías de extremidad superior y proporcionó un baseline basado en DenseNet-169 con transferencia de aprendizaje \[3\]. Posteriormente, se han explorado aspectos complementarios para la interpretación de modelos de clasificación, como la calibración de las probabilidades producidas por redes neuronales modernas \[11\].

En el ámbito de la detección de fracturas, se han desarrollado modelos orientados a identificar y localizar lesiones en regiones concretas, como la muñeca, el radio o el cúbito. Estos trabajos suelen requerir anotaciones de localización y abordan un problema más específico que la clasificación binaria de normalidad radiológica\[13\]. Aunque no constituyen el objetivo de este trabajo, son relevantes porque ilustran la diferencia entre detectar una patología concreta y reconocer la presencia de cualquier anomalía radiológica.

La siguiente tabla resume algunos trabajos y recursos relevantes para el presente proyecto.

Tabla 1: Trabajos y recursos de relevancia para el proyecto

+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+
| Trabajo o recurso    | Tarea                                  | Datos                               | Aportación principal                                                                           | Relación con este trabajo                                                                        |
+======================+========================================+=====================================+================================================================================================+==================================================================================================+
| MURA\[3\]            | Clasificación normal /anormal          | Radiografías de extremidad superior | Dataset de referencia y baseline DenseNet-169                                                  | Define la tarea y el tipo de etiquetas utilizadas                                                |
+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+
| Nabulsi et al.       | Clasificación normal/anormal           | Radiografías de tórax               | Sistema de deep learning para distinguir estudios normales y anormales, con validación externa | Ilustra una estrategia de evaluación de un sistema de cribado radiológico con validación externa |
|                      |                                        |                                     |                                                                                                |                                                                                                  |
| \[4\]                |                                        |                                     |                                                                                                |                                                                                                  |
+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+
| Thian et al.         | Detección y localización               | Radiografías de muñeca              | Detección y localización de fracturas de radio y cúbito                                        | Muestra la diferencia entre cribado y diagnóstico específico                                     |
|                      |                                        |                                     |                                                                                                |                                                                                                  |
| \[13\]               |                                        |                                     |                                                                                                |                                                                                                  |
+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+
| Bressem et al.\[14\] | Clasificación de imágenes radiológicas | Radiografías de tórax               | Comparación de arquitecturas de deep learning                                                  | Proporciona evidencia para la comparación de arquitecturas CNN                                   |
+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+
| Guo et al.\[11\]     | Calibración de redes neuronales        | Distintos dominios                  | Análisis de la calibración de probabilidades                                                   | Justifica la evaluación de la calibración en un sistema de cribado                               |
+----------------------+----------------------------------------+-------------------------------------+------------------------------------------------------------------------------------------------+--------------------------------------------------------------------------------------------------+

### 2.12 Justificación del enfoque propuesto

La revisión realizada muestra que la clasificación binaria de radiografías como normales o patológicas es una tarea bien definida y con precedentes sólidos en el análisis de imágenes musculoesqueléticas. Sin embargo, la utilidad clínica de un modelo de este tipo no depende únicamente de su capacidad discriminativa global, sino de su comportamiento en un escenario de cribado.

Por ello, este trabajo se plantea como un estudio de clasificación de normalidad radiológica en el que se evaluarán modelos de referencia y modelos basados en transferencia de aprendizaje. La evaluación incorporará métricas globales, análisis por región anatómica, evaluación por imagen y por estudio, y un análisis específico del punto de corte orientado a minimizar los falsos negativos y maximizar el valor predictivo negativo.

La contribución del trabajo consiste en evaluar de forma reproducible la capacidad de distintos modelos para identificar radiografías con alta probabilidad de normalidad y analizar su posible utilidad como apoyo preliminar al cribado radiológico.

### 2.13 Pregunta de investigación e hipótesis

A partir del estado del arte revisado, se formula la siguiente pregunta de investigación:

¿Hasta qué punto pueden los modelos de aprendizaje profundo identificar radiografías de miembro superior con alta probabilidad de normalidad, y qué rendimiento alcanzan como herramienta preliminar de cribado orientada a un alto valor predictivo negativo para patología radiológica?

La hipótesis de trabajo es la siguiente:

Los modelos basados en transferencia de aprendizaje pueden mejorar el rendimiento de clasificación respecto a un modelo de referencia sencillo. Además, mediante una selección adecuada del umbral de decisión, es posible obtener un punto de operación con alta sensibilidad para patología y un valor predictivo negativo elevado, aunque el rendimiento puede variar entre regiones anatómicas y estar condicionado por el desequilibrio de clases, la heterogeneidad de la etiqueta patológica y las características del conjunto de datos.

Esta hipótesis se entiende como una expectativa evaluable y no como una conclusión anticipada.

#  

# 3. Materiales y métodos

# 

### 3.1. Conjunto de datos

El conjunto de datos utilizado corresponde a MURA, un recurso público de radiografías musculoesqueléticas de extremidad superior destinado a la clasificación binaria de estudios radiográficos como normales o anormales. El conjunto incluye siete regiones anatómicas: hombro, húmero, codo, antebrazo, muñeca, mano y dedos.

Las imágenes están organizadas en estudios radiográficos. Cada estudio puede incluir una o más proyecciones y dispone de una única etiqueta global de normalidad o anormalidad, asignada por radiólogos durante la interpretación clínica. Los datos utilizados en este trabajo se distribuyen originalmente en dos particiones, denominadas train y valid. Su utilización para generar los conjuntos de entrenamiento, validación interna y evaluación final se describe en el apartado 3.4.

Las etiquetas se interpretan de la siguiente manera:

negative (0): estudio radiográfico etiquetado como normal.

positive (1): estudio radiográfico etiquetado como anormal.

La etiqueta positiva no se interpreta como equivalente a fractura ni identifica una enfermedad específica. Los estudios anormales pueden presentar fracturas, cambios degenerativos, material implantado ---como prótesis o dispositivos de osteosíntesis--- u otros hallazgos radiográficos. Por ello, el trabajo se plantea como un problema de clasificación de normalidad radiológica y no como un sistema de detección específica de fracturas o de diagnóstico diferencial.

La etiqueta se asigna a nivel de estudio y cada imagen hereda la etiqueta del estudio al que pertenece. Por tanto, no constituye una anotación independiente de cada imagen ni permite asegurar que la alteración sea visible en todas las proyecciones de un estudio positivo. En el procedimiento de modelado previsto, cada imagen recibirá una predicción individual y la probabilidad global del estudio se obtendrá mediante la media de las probabilidades de sus imágenes.

### 3.2. Verificación de integridad

Antes de aplicar cualquier transformación a las imágenes, se realizó una verificación de integridad de los archivos originales mediante sumas MD5. Para ello, se calculó la suma MD5 local de los archivos y se comparó con el valor de referencia de la columna md5_hash del fichero mura_v1_1.csv.

La comprobación permitió verificar la correspondencia entre los archivos locales y las referencias incluidas en dicho fichero. Los resultados y las incidencias de esta fase se documentan en el apartado correspondiente de la auditoría del conjunto de datos.

La verificación se efectuó sobre los archivos originales, antes de aplicar operaciones de redimensionado, conversión de canales u otras transformaciones. De este modo, la comparación con los valores de referencia no quedó condicionada por las modificaciones introducidas durante el preprocesamiento.

Esta comprobación de integridad se distingue de la auditoría de contenido de las imágenes, que se aborda de forma independiente.

### 3.3. Auditoría técnica

Una vez verificada la integridad de los archivos, se realizó una auditoría técnica del conjunto de datos. Esta fase tuvo como objetivo caracterizar las imágenes, detectar posibles problemas de calidad y generar los metadatos necesarios para el desarrollo posterior.

Se comprobaron los siguientes aspectos:

- Capacidad de apertura y lectura de todas las imágenes.

- Dimensiones originales.

- Número de canales.

- Formato de archivo.

- Rango de valores de intensidad.

- Presencia de imágenes vacías o corruptas.

- Búsqueda de duplicados exactos y casi-duplicados por contenido; las exclusiones resultantes se incorporaron a las particiones finales.

- Correspondencia entre rutas, identificadores, regiones anatómicas y etiquetas.

- Estructura de los identificadores de estudio.

  Se generó una tabla de metadatos que conservó, como mínimo, los siguientes campos:

<!-- -->

- Identificador de imagen.

- Identificador de estudio.

- Ruta del archivo.

- Región anatómica.

- Partición.

- Etiqueta normal/patológica.

- Dimensiones de la imagen.

- Número de canales.

- Formato.

- Estado de la verificación MD5.

- Estado de legibilidad.

  A partir de esta tabla se realizó un análisis exploratorio que incluyó:

<!-- -->

- Número total de imágenes y estudios.

- Distribución de imágenes y estudios por partición.

- Distribución por región anatómica.

- Distribución por etiqueta normal/patológica.

- Distribución conjunta de región anatómica y etiqueta.

- Número de imágenes por estudio.

- Presencia de desequilibrio entre clases.

- Identificación de posibles duplicados o inconsistencias.

  Los resultados del análisis exploratorio se presentaron mediante tablas y figuras descriptivas. Esta fase permitió identificar posibles sesgos, desequilibrios o limitaciones del conjunto antes de iniciar el entrenamiento de los modelos.

### 3.4. Partición de los datos

El conjunto original de MURA utilizado en este trabajo contiene dos particiones públicas: train y valid. Para evitar utilizar la misma partición en la selección del modelo, el ajuste de hiperparámetros, la selección del umbral de decisión y la evaluación final, se creó una validación interna a partir del conjunto train original.

La creación de la validación interna se realizó agrupando los estudios por paciente. La unidad de asignación entre train_internal y val_internal fue, por tanto, el identificador patient_id. Todos los estudios correspondientes a un mismo paciente, independientemente de su región anatómica o etiqueta, permanecieron en la misma partición interna.

La asignación se realizó mediante una estratificación basada en la región anatómica y la etiqueta de un estudio representativo de cada paciente. Este estudio se seleccionó de forma determinista, ordenando primero por región anatómica según la secuencia hombro, húmero, codo, antebrazo, muñeca, mano y dedos, y después por el número de estudio en orden ascendente. La región y la etiqueta del primer estudio de cada paciente definieron su estrato de asignación.

Dentro de cada estrato se seleccionó aleatoriamente aproximadamente el 15% de los pacientes para val_internal, utilizando la semilla 2026. Dado que un paciente puede tener estudios en distintas regiones o con etiquetas diferentes, este procedimiento no impone una proporción exacta del 15% en cada combinación de región y etiqueta del conjunto de estudios. Por ello, tras la asignación se comprobó la distribución real de todos los estudios de ambas particiones internas.

Tras la deduplicación y las exclusiones descritas más adelante en este apartado, la partición val_internal quedó compuesta por 1.677 pacientes, 2.002 estudios y 5.452 imágenes. Estas cifras representan el 15,00% de los pacientes, el 14,88% de los estudios y el 14,83% de las imágenes del conjunto train resultante. El resto se asignó a train_internal, que contiene 9.505 pacientes, 11.449 estudios y 31.319 imágenes.

La proporción de estudios anormales fue del 38,50% en train_internal y del 38,31% en val_internal. Las siete regiones anatómicas y ambas etiquetas quedaron representadas en las dos particiones internas. La proporción de estudios asignados a val_internal dentro de cada combinación de región anatómica y etiqueta osciló entre el \[MIN\]% y el \[MAX\]%.

La partición train_internal se utilizará para ajustar los parámetros de los modelos. La partición val_internal se utilizará para la parada temprana, la selección de hiperparámetros, la comparación entre arquitecturas y la selección del umbral de decisión.

La partición valid original se reservó íntegramente como conjunto de evaluación final, denominado test_final. Contiene 783 pacientes, 1.199 estudios y 3.196 imágenes. No se utilizará para seleccionar la arquitectura, ajustar hiperparámetros, realizar la parada temprana ni seleccionar el umbral. La evaluación definitiva sobre esta partición se realizará una vez fijadas las decisiones de modelado y el umbral, sin reajustarlos a partir de sus resultados.

La generación de las particiones incluyó comprobaciones de ausencia de pacientes, estudios y rutas de imagen compartidos entre train_internal, val_internal y test_final. También se verificó la existencia de los archivos de imagen referenciados, la coherencia entre las etiquetas de los CSV y las carpetas de estudio, y la asignación completa de todos los estudios e imágenes incluidos en los listados originales.

Posteriormente se realizó una búsqueda de imágenes duplicadas por contenido, tanto exactas como perceptuales, y se aplicaron las exclusiones resultantes junto con las exclusiones derivadas de la revisión visual. Estas exclusiones explican que el número final de imágenes sea inferior al de los listados originales. La versión final de las particiones es la utilizada en todos los análisis y experimentos posteriores.

Para documentar y reproducir la partición, se guardaron la semilla aleatoria, la proporción objetivo de validación interna, el criterio de estratificación, el orden de selección del estudio representativo, la fecha y hora de generación y las versiones del entorno utilizadas. Asimismo, se conservaron los listados de asignación por paciente, estudio e imagen, los resúmenes de distribución y las sumas SHA-256 de los CSV de entrada. Los resultados de la versión final se almacenaron en Data/splits_v5_perceptual_deduplicated/.

Tabla 2: Resultados tras la verificación

  ----------------------------------------------------------------------------------------------------------------------
  Partición        Pacientes   Estudios   Imágenes   Estudios normales   Estudios anormales   \% de estudios anormales
  ---------------- ----------- ---------- ---------- ------------------- -------------------- --------------------------
  train_internal   9.505       11.449     31.319     7.041               4.408                38,50%

  val_internal     1.677       2.002      5.452      1.235               767                  38,31%

  test_final       783         1.199      3.196      661                 538                  44,87%
  ----------------------------------------------------------------------------------------------------------------------

### 3.5 Preprocesamiento de imágenes

El preprocesamiento tiene como objetivo homogeneizar las imágenes y adaptarlas a los requisitos de entrada de los modelos, sin alterar su contenido clínico relevante. Las imágenes se convierten a tres canales mediante conversión a RGB, para ser compatibles con modelos preentrenados en ImageNet.

Posteriormente, se redimensionan a 224 × 224 píxeles preservando su relación de aspecto. El lado mayor se ajusta a 224 píxeles y se añade relleno negro hasta alcanzar la dimensión final. Los valores de intensidad se normalizan de forma individual para cada imagen, restando su media y dividiendo por su desviación estándar. Finalmente, las imágenes se convierten a tensores compatibles con PyTorch.

La resolución final de 224 × 224 píxeles se seleccionó para compatibilizar el pipeline con arquitecturas preentrenadas en ImageNet, equilibrando calidad de imagen, consumo de memoria y tiempo de entrenamiento. Las imágenes originales no se modifican: la conversión a RGB, el redimensionado y la normalización se aplican al cargar cada imagen.

No se aplicarán transformaciones que alteren de forma irrelevante o artificial el contenido radiológico, como rotaciones excesivas, inversiones aleatorias inapropiadas o modificaciones de contraste que puedan dificultar la interpretación de los hallazgos.

### 3.6 Aumento de datos

Se aplicará un aumento de datos moderado con el objetivo de mejorar la generalización de los modelos y reducir el riesgo de sobreajuste.

Las transformaciones consideradas son:

- Rotaciones de pequeño ángulo.

- Desplazamientos horizontales y verticales limitados.

- Escalado o zoom moderado.

- Ajustes leves de brillo y contraste.

- Recortes aleatorios conservadores, si procede.

  No se aplicarán transformaciones como inversiones horizontales o verticales indiscriminadas, rotaciones amplias ni deformaciones geométricas importantes, dado que pueden alterar la orientación anatómica o la interpretación radiológica de las imágenes.

  La estrategia de aumento se aplicará únicamente al conjunto de entrenamiento. Los conjuntos de validación y test, si existen, se procesarán sin aumento de datos para garantizar una evaluación estable y reproducible.

### 3.7 Modelos

Se comparará un modelo de referencia con al menos un modelo basado en transferencia de aprendizaje.

#### 3.7.1 Modelo de referencia

Se entrenó una red convolucional sencilla desde cero como modelo de referencia. Su objetivo no era obtener el mejor rendimiento posible, sino establecer una línea base interpretable y comparar el beneficio aportado por la transferencia de aprendizaje. La arquitectura incluyó capas convolucionales con activación ReLU, capas de agrupamiento, capas totalmente conectadas finales y una salida con una unidad y función sigmoide. La salida del modelo representa la probabilidad de que una imagen pertenezca a un estudio patológico.

La arquitectura incluirá:

- Capas convolucionales con funciones de activación ReLU.

- Capas de agrupamiento.

- Capas de normalización, si resulta apropiado.

- Capas totalmente conectadas finales.

- Capa de salida con una unidad y función sigmoide.

  La salida del modelo representará la probabilidad de que la imagen o el estudio sea patológico.

#### 3.7.2 Modelos basados en transferencia de aprendizaje

Se empleó una DenseNet-169 preentrenada en ImageNet como modelo principal basado en transferencia de aprendizaje. El clasificador final se sustituyó por una cabeza de clasificación binaria, que estima la probabilidad de que una imagen pertenezca a un estudio patológico. Ambos modelos se entrenaron exclusivamente con train_internal. La partición val_internal, creada a partir del conjunto train original mediante una separación agrupada por paciente, se empleó para la parada temprana, la selección del mejor checkpoint y la comparación entre modelos. La partición valid original de MURA se reservó íntegramente como test_final y no participó en ninguna decisión de modelado.

El modelo se entrenará utilizando exclusivamente la partición train_internal. La partición val_internal, creada a partir del conjunto train original de MURA mediante una separación agrupada por paciente, se empleará para la parada temprana, la selección de hiperparámetros, la comparación entre configuraciones de entrenamiento y la elección de la arquitectura definitiva. La partición valid original de MURA se reservará íntegramente como test_final y no participará en ninguna decisión de modelado.

La parada temprana se basará en una métrica definida previamente sobre val_internal. Como criterio principal se empleará el área bajo la curva ROC calculada a nivel de estudio, utilizando la media de las probabilidades de las imágenes de cada estudio. Si dos configuraciones alcanzan un rendimiento similar, se dará prioridad a aquella que mantenga una sensibilidad elevada sin comprometer excesivamente la especificidad.

Los hiperparámetros iniciales incluirán el optimizador, la tasa de aprendizaje, el tamaño de lote, el número máximo de épocas, la estrategia de congelación del backbone y el criterio de parada temprana. Cualquier ajuste se realizará exclusivamente mediante val_internal. La configuración finalmente seleccionada, junto con la semilla aleatoria, las curvas de pérdida y las métricas por época, se registrará para garantizar la reproducibilidad.

Una vez seleccionada la configuración definitiva, se conservará el mejor checkpoint obtenido durante el entrenamiento, definido por el rendimiento en val_internal. Posteriormente, se aplicará el umbral seleccionado en val_internal a test_final. No se realizará ningún ajuste adicional del modelo ni del umbral a partir de los resultados obtenidos en test_final.

### 3.8 Entrenamiento

El entrenamiento se realizó en Python con PyTorch, utilizando un entorno reproducible basado en Conda y ejecutado en RunPod con aceleración por GPU. Se empleó la función de pérdida BCEWithLogitsLoss, el optimizador Adam, un tamaño de lote de 64 imágenes y la semilla aleatoria 2026. La parada temprana se basó en el AUROC calculado a nivel de estudio en val_internal, utilizando la media de las probabilidades de las imágenes de cada estudio. Se aplicó un planificador ReduceLROnPlateau en modo de maximización, con factor de reducción 0,5 y paciencia de dos épocas.

Se realizó primero una prueba piloto para comprobar la carga de imágenes, la generación de lotes, el funcionamiento de la GPU y la estabilidad del proceso. Posteriormente, se entrenó la CNN sencilla durante un máximo de 30 épocas y DenseNet-169 durante un máximo de 15 épocas, con una paciencia de cinco épocas para la parada temprana. En ambos casos se registraron la configuración, las curvas de pérdida, las métricas por época, el tiempo de ejecución, el uso máximo de memoria de GPU y el checkpoint con mejor rendimiento en val_internal.

Se entrenó una CNN sencilla como modelo de referencia durante 30 épocas. La mejor AUROC por estudio en val_internal fue de 0,82237, alcanzada en la época 29; el modelo se conservó en el checkpoint simple_cnn_best.pt.

Posteriormente, se entrenó una DenseNet-169 preentrenada en ImageNet mediante transferencia de aprendizaje, con una tasa de aprendizaje de $1 \times 10^{- 4}$, un tamaño de lote de 64, un máximo de 15 épocas y paciencia de 5 épocas. El entrenamiento se detuvo de forma temprana en la época 12 y el mejor modelo correspondió a la época 7, con una AUROC por estudio de 0,87186 en val_internal. El checkpoint seleccionado fue densenet169_best.pt.

Las curvas de entrenamiento y validación se registraron en training_curves.png para ambos modelos. No se realizó un entrenamiento prolongado de la CNN sencilla, que se mantuvo como modelo de referencia de 30 épocas. DenseNet-169 se seleccionó como modelo principal.

### 3.9 Evaluación

La evaluación de los modelos se realizó principalmente a nivel de estudio radiológico. Para obtener la probabilidad asignada a cada estudio, se calculó la media de las probabilidades predichas para las imágenes que lo componen. Esta estrategia se adoptó como criterio principal de agregación tras compararla con la agregación por máximo.

La comparación entre ambas estrategias se realizó exclusivamente en val_internal. La agregación por media obtuvo mejores resultados en AUROC y AUPRC para ambos modelos, por lo que se seleccionó como estrategia definitiva de agregación por estudio.

La CNN sencilla alcanzó una AUROC por estudio de 0,82237 y un AUPRC de 0,76096 en val_internal utilizando la media. Con la agregación por máximo, obtuvo una AUROC de 0,81273 y un AUPRC de 0,75319. DenseNet-169 alcanzó una AUROC de 0,87186 y un AUPRC de 0,83603 con la media, frente a 0,86884 y 0,83245, respectivamente, con el máximo.

Por tanto, la media de las probabilidades por imagen se utilizó como criterio de agregación definitivo para la evaluación por estudio en las fases posteriores del trabajo.

Tabla 3: Comparación de estrategias de agregación por estudio en val_internal. La media de las probabilidades de las imágenes de cada estudio obtuvo mejores resultados que el máximo en AUROC y AUPRC para ambos modelos.

  ------------------------------------------------------------------------
  Modelo                  Agregación          AUROC         AUPRC
  ----------------------- ------------------- ------------- --------------
  CNN sencilla            Media               0,82237       0,76096

  CNN sencilla            Máximo              0,81273       0,75319

  DenseNet-169            Media               0,87186       0,83603

  DenseNet-169            Máximo              0,86884       0,83245
  ------------------------------------------------------------------------

### 3.10 Selección del umbral de decisión

El umbral de decisión se seleccionó exclusivamente en la partición val_internal, utilizando las probabilidades por estudio obtenidas mediante la media de las probabilidades de las imágenes que componen cada estudio. El criterio de selección priorizó una sensibilidad igual o superior al 95% y, entre los umbrales que cumplían este requisito, se eligió el que proporcionaba la mayor especificidad.

Esta estrategia respondió al objetivo de reducir el número de falsos negativos en un contexto de cribado. Un umbral bajo favorece la detección de estudios con alguna anomalía radiológica, a costa de incrementar el número de falsos positivos que requerirían revisión posterior por un profesional sanitario.

El umbral seleccionado fue de 0,140 para la CNN sencilla y de 0,032 para DenseNet-169. En val_internal, la CNN sencilla alcanzó una sensibilidad del 95,2%, una especificidad del 34,6% y un VPN del 92,0%, con 37 falsos negativos y 808 falsos positivos. DenseNet-169 alcanzó una sensibilidad del 95,0%, una especificidad del 38,4% y un VPN del 92,6%, con 38 falsos negativos y 761 falsos positivos.

Los umbrales seleccionados en val_internal se aplicaron posteriormente una única vez a test_final, sin realizar ningún reajuste ni optimización adicional en esta partición. Esta decisión permite evaluar el comportamiento de los modelos y de los umbrales en un conjunto de datos no utilizado para su calibración.

Tabla 4: Umbrales de decisión seleccionados en val_internal y métricas asociadas. El umbral se eligió priorizando una sensibilidad igual o superior al 95% y, entre los umbrales que cumplían ese criterio, la mayor especificidad.

  ----------------------------------------------------------------------------------------------------
  Modelo         Umbral   Sensibilidad   Especificidad   VPN     Falsos negativos   Falsos positivos
  -------------- -------- -------------- --------------- ------- ------------------ ------------------
  CNN sencilla   0,140    95,2%          34,6%           92,0%   37                 808

  DenseNet-169   0,032    95,0%          38,4%           92,6%   38                 761
  ----------------------------------------------------------------------------------------------------

### 3.11 Evaluación por imagen y por estudio

La evaluación principal se realizó a nivel de estudio radiológico, utilizando la media de las probabilidades de las imágenes que componen cada estudio. Se calcularon las métricas globales de AUROC y AUPRC en las particiones val_internal y test_final, así como métricas específicas por región anatómica.

La CNN sencilla alcanzó una AUROC por estudio de 0,822 en val_internal y de 0,809 en test_final. En AUPRC, obtuvo 0,761 en validación interna y 0,802 en test final. DenseNet-169 alcanzó una AUROC de 0,872 en val_internal y de 0,867 en test_final, con valores de AUPRC de 0,836 y 0,863, respectivamente.

DenseNet-169 superó a la CNN sencilla en AUROC y AUPRC en ambas particiones. Para cuantificar la incertidumbre de estas estimaciones, se calcularon intervalos de confianza bootstrap del 95% mediante 2.000 remuestreos por estudio, con reemplazo. Los intervalos de ambos modelos no se solaparon ni en AUROC ni en AUPRC, ni en val_internal ni en test_final.

Se generaron curvas ROC y de precisión-recall por estudio para ambos modelos en val_internal y test_final. En el análisis por región anatómica, DenseNet-169 superó a la CNN sencilla en AUROC y AUPRC en las siete regiones consideradas, tanto en val_internal como en test_final. Las regiones de mano y hombro mostraron un rendimiento relativamente menor. En muñeca, ambos modelos alcanzaron una AUROC similar en test_final, de 0,877.

Tabla 5: Métricas globales por estudio en val_internal y test_final. La probabilidad de cada estudio se obtuvo como la media de las probabilidades de sus imágenes.

  ------------------------------------------------------------------------
  Modelo                Partición               AUROC        AUPRC
  --------------------- ----------------------- ------------ -------------
  CNN sencilla          val_internal            0,822        0,761

  DenseNet-169          val_internal            0,872        0,836

  CNN sencilla          test_final              0,809        0,802

  DenseNet-169          test_final              0,867        0,863
  ------------------------------------------------------------------------

Tabla 6: Intervalos de confianza bootstrap del 95% para AUROC y AUPRC por estudio. Se realizaron 2.000 remuestreos por estudio, con reemplazo.

  ---------------------------------------------------------------------------------
  Modelo y partición              AUROC \[IC 95%\]         AUPRC \[IC 95%\]
  ------------------------------- ------------------------ ------------------------
  CNN sencilla, val_internal      0,822 \[0,803--0,841\]   0,761 \[0,730--0,790\]

  DenseNet-169, val_internal      0,872 \[0,854--0,889\]   0,836 \[0,809--0,861\]

  CNN sencilla, test_final        0,809 \[0,786--0,833\]   0,802 \[0,771--0,832\]

  DenseNet-169, test_final        0,867 \[0,846--0,888\]   0,863 \[0,834--0,889\]
  ---------------------------------------------------------------------------------

### 

### 

### 

### 

![](media/image7.png){width="5.905555555555556in" height="2.4541666666666666in"}Figura 4: Curvas ROC y precisión-recall de DenseNet-169 en val_internal.

### 

![](media/image8.png){width="5.905555555555556in" height="2.4541666666666666in"}Figura 5: Curvas ROC y precisión-recall de DenseNet-169 en test_final.

### 

### 3.12 Análisis de errores

El análisis de errores se realizó en la partición test_final, aplicando los umbrales seleccionados en val_internal sin reoptimización posterior. Se construyeron matrices de confusión por estudio para la CNN sencilla y DenseNet-169, utilizando la media de las probabilidades de las imágenes que componen cada estudio.

La CNN sencilla clasificó correctamente 242 estudios normales y 493 estudios con alguna anomalía radiológica, mientras que generó 419 falsos positivos y 45 falsos negativos. DenseNet-169 clasificó correctamente 257 estudios normales y 497 estudios con alguna anomalía radiológica, con 404 falsos positivos y 41 falsos negativos.

DenseNet-169 obtuvo mejores resultados en todas las métricas derivadas de la matriz de confusión. Alcanzó una sensibilidad del 92,4%, una especificidad del 38,9%, un VPN del 86,2%, un VPP del 55,2% y un F1 de 0,691. La CNN sencilla obtuvo una sensibilidad del 91,6%, una especificidad del 36,6%, un VPN del 84,3%, un VPP del 54,1% y un F1 de 0,680.

La sensibilidad obtenida en test_final fue inferior al objetivo del 95% establecido durante la selección del umbral en val_internal. Este descenso es esperable al trasladar un umbral entre particiones sin reoptimizarlo. La baja especificidad es consecuencia de priorizar la reducción de falsos negativos en un contexto de cribado. Este comportamiento implica un número elevado de falsos positivos, que deberían ser revisados posteriormente por un profesional sanitario.

En test_final, la CNN sencilla generó 45 falsos negativos y DenseNet-169, 41. Setenta estudios patológicos fueron clasificados como normales por al menos uno de los dos modelos, mientras que 16 fueron falsos negativos para ambos. La tasa de falsos negativos comunes fue del 2,97%. La mayoría de los falsos negativos fueron exclusivos de cada modelo: 29 para la CNN sencilla y 25 para DenseNet-169.

La revisión visual de los 16 falsos negativos comunes sugirió que buena parte de los casos correspondía a imágenes de calidad limitada o con hallazgos poco evidentes. En algunos casos, sin embargo, la alteración era visualmente identificable. Por tanto, los errores no pueden atribuirse exclusivamente a la calidad de las imágenes.

Esta revisión fue cualitativa, realizada por un único revisor y sin protocolo de valoración estandarizado. En consecuencia, no constituye una validación radiológica independiente ni permite establecer una causa definitiva de los falsos negativos.

Tabla 7: Matrices de confusión por estudio en test_final. Los umbrales aplicados fueron 0,140 para la CNN sencilla y 0,032 para DenseNet-169.

  -----------------------------------------------------------------------------------------------------
  Modelo         Umbral   VN    FP    FN   VP    Sensibilidad   Especificidad   VPN     VPP     F1
  -------------- -------- ----- ----- ---- ----- -------------- --------------- ------- ------- -------
  CNN sencilla   0,140    242   419   45   493   91,6%          36,6%           84,3%   54,1%   0,680

  DenseNet-169   0,032    257   404   41   497   92,4%          38,9%           86,2%   55,2%   0,691
  -----------------------------------------------------------------------------------------------------

Tabla 8: Resumen de falsos negativos en test_final. Se incluyen los falsos negativos obtenidos por cada modelo y la probabilidad media asignada a los estudios incorrectamente clasificados como normales.

  ------------------------------------------------------------------------
  Indicador                                CNN sencilla   DenseNet-169
  ---------------------------------------- -------------- ----------------
  Falsos negativos                         45             41

  Tasa de falsos negativos                 8,36%          7,62%

  Probabilidad media en falsos negativos   0,107          0,016
  ------------------------------------------------------------------------

![](media/image9.png){width="2.8819444444444446in" height="2.2354166666666666in"}Figura 6: Matriz de confusión DENSENET169

### 

### 3.13 Reproducibilidad

Para garantizar la reproducibilidad del trabajo, se documentaron el origen y la versión del conjunto de datos MURA, el procedimiento de verificación de integridad de las imágenes, las transformaciones aplicadas durante el preprocesamiento y la estrategia de partición utilizada. La separación entre val_internal y test_final se mantuvo durante todo el proceso, evitando la fuga de información entre particiones.

Se registraron las versiones de Python, las librerías y las dependencias empleadas. El entorno Conda se documentó mediante los archivos environment.yml y requirements.txt, con las versiones de las dependencias fijadas para facilitar la reproducción del entorno de ejecución.

Se utilizó control de versiones con Git para mantener la trazabilidad del código y de los cambios realizados durante el desarrollo. Se registraron las semillas aleatorias, los hiperparámetros de entrenamiento, las métricas obtenidas y los criterios de selección de modelos.

Los resultados de cada experimento, los modelos entrenados y los checkpoints generados se conservaron en los directorios de resultados correspondientes. En particular, se registraron las curvas de entrenamiento, las métricas de validación, los checkpoints de los mejores modelos y las predicciones generadas con dichos modelos.

La ejecución se realizó en RunPod mediante una instancia GPU NVIDIA RTX PRO 6000 Blackwell Server Edition MIG 1g.24gb, con PyTorch 2.8.0+cu128 y torchvision 0.23.0+cu128. Durante los entrenamientos se registraron el tiempo por época, el uso máximo de memoria de GPU, las métricas de validación, los checkpoints y las predicciones generadas con el mejor modelo.

### 3.14 Herramientas y tecnologías

Tabla 9: Componentes tecnológicos

  ------------------------------------------------------------------------------------------------------------------------------------------------------
  Componente                  Herramienta o tecnología   Justificación
  --------------------------- -------------------------- -----------------------------------------------------------------------------------------------
  Lenguaje de programación    Python                     Ecosistema consolidado para aprendizaje automático, visión por computador y análisis de datos

  Gestión del entorno         Conda                      Facilita la reproducibilidad y la gestión de dependencias

  Aprendizaje profundo        PyTorch                    Proporciona implementaciones estables de CNN y transferencia de aprendizaje

  Procesamiento de imágenes   Pillow y torchvision       Permiten cargar, transformar y preprocesar imágenes

  Análisis de datos           Pandas y NumPy             Facilitan la gestión de metadatos y el análisis exploratorio

  Visualización               Matplotlib y Seaborn       Permiten generar figuras descriptivas, curvas y matrices de confusión

  Evaluación                  scikit-learn               Proporciona métricas de clasificación, curvas ROC y curvas precisión-recall

  Entrenamiento con GPU       RunPod                     Permite utilizar instancias GPU bajo demanda

  Control de versiones        Git                        Garantiza la trazabilidad del código y de los cambios

  Gestión bibliográfica       Zotero                     Facilita la gestión y el formato de las referencias
  ------------------------------------------------------------------------------------------------------------------------------------------------------

La ejecución se realizó en RunPod mediante una instancia GPU NVIDIA RTX PRO 6000 Blackwell Server Edition MIG 1g.24gb, con PyTorch 2.8.0+cu128 y torchvision 0.23.0+cu128. Se utilizó matplotlib 3.11.2 para generar las curvas de entrenamiento. Durante los entrenamientos se registraron el tiempo por época, el uso máximo de memoria de GPU, las métricas de validación, los checkpoints y las predicciones generadas con el mejor modelo.

# 4. Resultados

### 4.1 Verificación de integridad del conjunto de datos

Se verificó la integridad del inventario completo mediante la comparación del tamaño de archivo y, cuando el tamaño coincidía, del valor MD5 codificado en Base64 con la referencia proporcionada. La comprobación se realizó sobre las 40.013 entradas incluidas en el inventario, antes de cualquier transformación de las imágenes.

Los resultados fueron los siguientes:

Tabla 10: Resultados de la verificación de integridad

  -------------------------------------------------------------------------
  Resultado                                          Número de entradas
  -------------------------------------------------- ----------------------
  Tamaño y MD5 correctos                             40.013

  Tamaño incorrecto                                  0

  MD5 incorrecto                                     0

  Archivo ausente o ilegible según la comprobación   0
  -------------------------------------------------------------------------

Por tanto, no se detectaron discrepancias de integridad en el inventario verificado. Esta comprobación garantiza que los archivos originales utilizados como base del análisis coinciden con la referencia proporcionada.

### 4.2 Conciliación del inventario y de los listados de imágenes

Se comparó el inventario verificado con los listados de imágenes de las particiones de entrenamiento y validación. El conjunto analizado contiene 40.005 imágenes, frente a las 40.013 entradas del inventario completo.

Tabla 11: Verificación de rutas

  -----------------------------------------------------------------------
  Comprobación                                          Resultado
  ----------------------------------------------------- -----------------
  Rutas únicas en el inventario                         40.013

  Rutas únicas en train y valid                         40.005

  Rutas duplicadas en train y valid                     0

  Rutas presentes solo en el inventario                 8

  Rutas presentes solo en train o valid                 0
  -----------------------------------------------------------------------

La diferencia de ocho entradas queda explicada por cuatro archivos con prefijo .\_ y cuatro ficheros CSV que no corresponden a imágenes del análisis. Todas las imágenes referenciadas en los listados de train y valid están presentes en el inventario verificado.

### 4.3 Legibilidad de las imágenes

Se comprobó la legibilidad de las 40.005 imágenes referenciadas en las particiones de entrenamiento y validación. Para cada imagen se utilizó la función Image.verify() de Pillow, se volvió a abrir el archivo y se forzó su decodificación mediante Image.load(). Además, se comprobó que la anchura y la altura fueran mayores que cero.

Tabla 12: Legibilidad de imágenes

  -----------------------------------------------------------------------
  Resultado                            Número de imágenes
  ------------------------------------ ----------------------------------
  Imágenes comprobadas                 40.005

  Imágenes legibles                    40.005

  Imágenes con error                   0
  -----------------------------------------------------------------------

Todas las imágenes superaron la verificación y la decodificación con Pillow. Este resultado acredita que los archivos pueden abrirse y procesarse correctamente, aunque no equivale a una evaluación de la calidad visual, del contenido radiológico ni de la corrección de las etiquetas.

### 4.4 Metadatos generados

A partir de los listados verificados se generaron dos tablas de metadatos reutilizables:

- metadata_images.csv: una fila por imagen.

- metadata_studies.csv: una fila por estudio.

  La tabla de metadatos por imagen incluye la partición, la región anatómica, el identificador del paciente, el identificador del estudio, la etiqueta del estudio, el nombre y la ruta relativa de la imagen. La tabla por estudio incluye, además, el número de imágenes que componen cada estudio.

  El conjunto final queda caracterizado de la siguiente manera:

  Tabla 13: Composición de los grupos de entrenamiento y validación

  ------------------------------------------------------------------------
  Partición      Imágenes        Estudios       Pacientes únicos
  -------------- --------------- -------------- --------------------------
  Train          36.808          13.457         11.184

  Valid          3.197           1.199          783

  **Total**      **40.005**      **14.656**     **11.967**
  ------------------------------------------------------------------------

No se detectaron identificadores de pacientes ni de estudios compartidos entre las particiones de entrenamiento y validación. Esta comprobación reduce el riesgo de fuga de información entre particiones, aunque no sustituye una búsqueda exhaustiva de duplicados por contenido de imagen.

### 4.5 Distribución global por partición y etiqueta

El análisis de distribución se realizó utilizando el estudio como unidad principal de análisis y la imagen como unidad complementaria. La etiqueta asociada a cada imagen procede del estudio al que pertenece y no representa una anotación independiente de dicha imagen.

Tabla 14: Distribución global de estudios por etiqueta

  --------------------------------------------------------------------------------------------------
  Partición   Estudios normales   Estudios patológicos   Total        \% normales   \% patológicos
  ----------- ------------------- ---------------------- ------------ ------------- ----------------
  Train       8.280               5.177                  13.457       61,53%        38,47%

  Valid       661                 538                    1.199        55,13%        44,87%

  **Total**   **8.941**           **5.715**              **14.656**   **61,00%**    **39,00%**
  --------------------------------------------------------------------------------------------------

En ambas particiones predominan los estudios normales. No obstante, la proporción de estudios patológicos es mayor en validación, con una diferencia de 6,40 puntos porcentuales respecto al conjunto de entrenamiento. Esta diferencia deberá tenerse en cuenta al interpretar las métricas globales y al seleccionar el punto de corte del modelo.

### 4.6 Distribución de estudios por región anatómica

Las siete regiones anatómicas están representadas en ambas particiones. Sin embargo, su peso relativo no es uniforme ni proporcional entre train y valid.

Tabla 15: Distribución por región anatómica

  ---------------------------------------------------------------------------------
  Región anatómica    Estudios train   \% train      Estudios valid   \% valid
  ------------------- ---------------- ------------- ---------------- -------------
  Codo                1.754            13,03%        158              13,18%

  Dedo                1.935            14,38%        175              14,60%

  Antebrazo           877              6,52%         133              11,09%

  Mano                2.018            15,00%        167              13,93%

  Húmero              592              4,40%         135              11,26%

  Hombro              2.821            20,96%        194              16,18%

  Muñeca              3.460            25,71%        237              19,77%

  **Total**           **13.457**       **100,00%**   **1.199**        **100,00%**
  ---------------------------------------------------------------------------------

En el conjunto de entrenamiento, la muñeca es la región más representada, con 3.460 estudios (25,71%), seguida del hombro, con 2.821 estudios (20,96%). El húmero es la región menos representada, con 592 estudios (4,40%).

![](media/image11.png){width="5.905555555555556in" height="3.247916666666667in"}Figura 8: Porcentaje de estudios de cada región anatómica sobre el total de estudios de su partición, comparando los conjuntos de entrenamiento y validación. Elaboración propia a partir de metadata_studies.csv.

La composición regional de validación difiere de la del conjunto de entrenamiento. Húmero y antebrazo presentan una representación relativa mayor en validación, mientras que disminuye el peso relativo de muñeca y hombro. Esta diferencia no implica, por sí sola, que las particiones estén incorrectamente construidas, pero sí indica que la validación no reproduce proporcionalmente la composición anatómica del conjunto de entrenamiento.

### 4.7 Distribución de etiquetas por región anatómica

La proporción de estudios patológicos varía de forma relevante entre regiones anatómicas y entre particiones.

#### 4.7.1 Conjunto de entrenamiento

Tabla 16: Distribución por region anatomica en conjunto de entrenamiento.

  --------------------------------------------------------------------------------------
  Región anatómica   Estudios normales   Estudios patológicos   Total   \% patológicos
  ------------------ ------------------- ---------------------- ------- ----------------
  Codo               1.094               660                    1.754   37,63%

  Dedo               1.280               655                    1.935   33,85%

  Antebrazo          590                 287                    877     32,73%

  Mano               1.497               521                    2.018   25,82%

  Húmero             321                 271                    592     45,78%

  Hombro             1.364               1.457                  2.821   51,65%

  Muñeca             2.134               1.326                  3.460   38,32%
  --------------------------------------------------------------------------------------

En el conjunto de entrenamiento, el porcentaje de estudios patológicos oscila entre el 25,82% en mano y el 51,65% en hombro. La mano es la región con mayor predominio de estudios normales, mientras que el hombro es la única región en la que el número de estudios patológicos supera al de estudios normales.

#### 4.7.2 Conjunto de validación

Tabla 17: Distribución por region anatomica en conjunto de validación.

  --------------------------------------------------------------------------------------
  Región anatómica   Estudios normales   Estudios patológicos   Total   \% patológicos
  ------------------ ------------------- ---------------------- ------- ----------------
  Codo               92                  66                     158     41,77%

  Dedo               92                  83                     175     47,43%

  Antebrazo          69                  64                     133     48,12%

  Mano               101                 66                     167     39,52%

  Húmero             68                  67                     135     49,63%

  Hombro             99                  95                     194     48,97%

  Muñeca             140                 97                     237     40,93%
  --------------------------------------------------------------------------------------

En el conjunto de validación, los estudios normales predominan en todas las regiones. La proporción de estudios patológicos oscila entre el 39,52% en mano y el 49,63% en húmero.

![](media/image12.png){width="5.905555555555556in" height="3.247916666666667in"}Figura 9: Porcentaje de estudios patológicos dentro de cada región anatómica y partición. La etiqueta positiva indica la presencia de cualquier anomalía radiológica y no un diagnóstico de una patología concreta. Elaboración propia a partir de metadata_studies.csv.

### 4.8 Comparación de la proporción de estudios patológicos entre particiones

La siguiente tabla compara el porcentaje de estudios patológicos entre train y valid. La diferencia se calculó como el porcentaje de estudios positivos en valid menos el porcentaje de estudios positivos en train.

Tabla 18: Comparación de la proporción de estudios entre conjuntos.

  ------------------------------------------------------------------------------------------------
  Región anatómica   \% patológicos train   \% patológicos valid   Diferencia valid − train
  ------------------ ---------------------- ---------------------- -------------------------------
  Codo               37,63%                 41,77%                 +4,14 puntos porcentuales

  Dedo               33,85%                 47,43%                 +13,58 puntos porcentuales

  Antebrazo          32,73%                 48,12%                 +15,40 puntos porcentuales

  Mano               25,82%                 39,52%                 +13,70 puntos porcentuales

  Húmero             45,78%                 49,63%                 +3,85 puntos porcentuales

  Hombro             51,65%                 48,97%                 −2,68 puntos porcentuales

  Muñeca             38,32%                 40,93%                 +2,60 puntos porcentuales

  **Global**         **38,47%**             **44,87%**             **+6,40 puntos porcentuales**
  ------------------------------------------------------------------------------------------------

Los mayores incrementos de la proporción de estudios patológicos en validación se observan en antebrazo, mano y dedo. El hombro es la única región en la que la proporción de estudios positivos es inferior en validación respecto al conjunto de entrenamiento.

### 4.9 Análisis complementario por imagen

El conjunto contiene 36.808 imágenes en entrenamiento y 3.197 en validación. El análisis por imagen permite caracterizar el volumen de datos disponible para el entrenamiento, pero debe interpretarse de forma distinta al análisis por estudio.

En el análisis por estudio, cada estudio aporta una observación. En el análisis por imagen, la contribución de cada estudio depende del número de proyecciones o imágenes que contiene. Por ejemplo, en codo dentro del conjunto de entrenamiento, el 37,63% de los estudios son patológicos, mientras que el 40,68% de las imágenes pertenecen a estudios patológicos.

Por esta razón, ambos análisis no son intercambiables. En este trabajo se mantiene el estudio como unidad principal de análisis y la imagen como unidad complementaria.

#### 4.9.1 Dimensiones, relación de aspecto y canales de las imágenes

Se caracterizaron las dimensiones, la relación de aspecto y los modos de imagen de las 39.993 imágenes incluidas en los listados filtrados. La anchura osciló entre 89 y 512 píxeles y la altura entre 132 y 512 píxeles. La altura mediana fue de 512 píxeles en todas las regiones anatómicas, mientras que la anchura mediana varió entre 379 píxeles en dedo y 509 píxeles en hombro.

La relación de aspecto, definida como anchura dividida entre altura, presentó valores entre 0,174 y 3,879. Las medianas regionales fueron inferiores a 1, con valores entre 0,740 en dedo y 0,994 en hombro, lo que refleja una presentación predominantemente vertical o próxima al formato cuadrado según la región.

En cuanto al formato, 24.011 imágenes (60,04%) estaban almacenadas en modo L, con un canal, y 15.982 (39,96%) en modo RGB, con tres canales. Se generaron tablas globales, por región y por partición y región, así como figuras descriptivas de dimensiones, relación de aspecto y distribución de canales.

### 4.10 Resultados de modelos

Se entrenó una CNN sencilla como modelo de referencia y una DenseNet-169 preentrenada en ImageNet como modelo basado en transferencia de aprendizaje. La evaluación principal se realizó a nivel de estudio, utilizando la media de las probabilidades de las imágenes que componen cada estudio.

La CNN sencilla alcanzó una AUROC por estudio de 0,822 en val_internal y de 0,809 en test_final. En AUPRC, obtuvo 0,761 en validación interna y 0,802 en test final. DenseNet-169 alcanzó una AUROC de 0,872 en val_internal y de 0,867 en test_final, con valores de AUPRC de 0,836 y 0,863, respectivamente.

DenseNet-169 superó a la CNN sencilla en AUROC y AUPRC en ambas particiones. Para cuantificar la incertidumbre de estas estimaciones, se calcularon intervalos de confianza bootstrap del 95% mediante 2.000 remuestreos por estudio, con reemplazo. Los intervalos de ambos modelos no se solaparon ni en AUROC ni en AUPRC, ni en val_internal ni en test_final.

En el análisis por región anatómica, DenseNet-169 superó a la CNN sencilla en AUROC y AUPRC en las siete regiones consideradas, tanto en val_internal como en test_final. Las regiones de mano y hombro mostraron un rendimiento relativamente menor. En muñeca, ambos modelos alcanzaron una AUROC similar en test_final, de 0,877.

Por ello, DenseNet-169 se seleccionó como modelo principal. La CNN sencilla se mantuvo como modelo de referencia, útil para contextualizar la mejora obtenida mediante transferencia de aprendizaje.

Tabla 19: Métricas globales por estudio en val_internal y test_final. La probabilidad de cada estudio se obtuvo como la media de las probabilidades de sus imágenes.

  ------------------------------------------------------------------------
  Modelo                Partición               AUROC        AUPRC
  --------------------- ----------------------- ------------ -------------
  CNN sencilla          val_internal            0,822        0,761

  DenseNet-169          val_internal            0,872        0,836

  CNN sencilla          test_final              0,809        0,802

  DenseNet-169          test_final              0,867        0,863
  ------------------------------------------------------------------------

Tabla 20: Intervalos de confianza bootstrap del 95% para AUROC y AUPRC por estudio. Se realizaron 2.000 remuestreos por estudio, con reemplazo.

  ---------------------------------------------------------------------------------
  Modelo y partición              AUROC \[IC 95%\]         AUPRC \[IC 95%\]
  ------------------------------- ------------------------ ------------------------
  CNN sencilla, val_internal      0,822 \[0,803--0,841\]   0,761 \[0,730--0,790\]

  DenseNet-169, val_internal      0,872 \[0,854--0,889\]   0,836 \[0,809--0,861\]

  CNN sencilla, test_final        0,809 \[0,786--0,833\]   0,802 \[0,771--0,832\]

  DenseNet-169, test_final        0,867 \[0,846--0,888\]   0,863 \[0,834--0,889\]
  ---------------------------------------------------------------------------------

# 5. Discusión

### 5.1 Alcance de la discusión

Este capítulo se completará cuando finalicen el entrenamiento y la evaluación de los modelos de clasificación. En su versión actual, se discuten los resultados obtenidos durante la verificación, la auditoría técnica y el análisis exploratorio del conjunto de datos, así como las implicaciones metodológicas y éticas derivadas de sus características.

El trabajo se plantea como un estudio de clasificación binaria de radiografías de miembro superior como normales o patológicas. La etiqueta positiva se interpreta como la presencia de cualquier anomalía radiológica y no como un diagnóstico de una patología concreta. Por esta razón, los resultados no permitirán identificar la causa de una etiqueta positiva ni realizar un diagnóstico diferencial entre fractura, artrosis, material de osteosíntesis u otras alteraciones.

### 5.2 Calidad e integridad del conjunto de datos

La verificación de integridad no detectó discrepancias en las 40.013 entradas del inventario. Todas las imágenes referenciadas en las particiones de entrenamiento y validación, un total de 40.005, superaron la comprobación de legibilidad y decodificación mediante Pillow.

Estos resultados indican que el conjunto disponible es técnicamente consistente y adecuado como base para el desarrollo del pipeline de preprocesamiento y entrenamiento. No obstante, la comprobación de legibilidad no equivale a una evaluación de la calidad visual de las imágenes, de la corrección de las etiquetas ni de la representatividad clínica del conjunto.

La diferencia entre las 40.013 entradas del inventario y las 40.005 imágenes del análisis queda explicada por la presencia de archivos auxiliares y ficheros CSV que no corresponden a imágenes. No se detectaron rutas duplicadas ni identificadores de pacientes o estudios compartidos entre las particiones de entrenamiento y validación.

### 5.3 Composición del conjunto de datos

El conjunto está formado por 40.005 imágenes agrupadas en 14.656 estudios y correspondientes a 11.967 pacientes. Las siete regiones anatómicas del miembro superior están representadas en ambas particiones, aunque con volúmenes muy distintos.

En el conjunto de entrenamiento, muñeca y hombro son las regiones más representadas, mientras que húmero y antebrazo presentan una representación menor. Esta heterogeneidad deberá tenerse en cuenta al interpretar el rendimiento global de los modelos, ya que las regiones con mayor número de estudios tendrán un peso mayor en las métricas agregadas.

La evaluación global deberá complementarse, siempre que sea posible, con un análisis diferenciado por región anatómica. De este modo se podrá identificar si el rendimiento del modelo es homogéneo o si existen diferencias relevantes entre regiones.

### 5.4 Diferencias entre particiones

La partición de validación no reproduce proporcionalmente la composición regional del conjunto de entrenamiento. Húmero y antebrazo tienen una representación relativa mayor en validación, mientras que muñeca y hombro presentan un peso relativo inferior.

Asimismo, la proporción de estudios patológicos es mayor en validación que en entrenamiento: 44,87% frente a 38,47%. Esta diferencia puede afectar a métricas dependientes de la prevalencia, como el valor predictivo positivo y el valor predictivo negativo.

Por esta razón, los resultados obtenidos en validación deberán interpretarse considerando la composición específica de esta partición. En particular, el valor predictivo negativo no podrá extrapolarse directamente a otras poblaciones o contextos clínicos con prevalencias distintas.

### 5.5 Implicaciones para el entrenamiento

La distribución observada tiene varias implicaciones metodológicas. En primer lugar, el desequilibrio entre clases y entre regiones aconseja no basar la evaluación únicamente en la exactitud. Será necesario utilizar métricas que permitan analizar el comportamiento del modelo frente a cada clase, como la sensibilidad, la especificidad, el F1-score, el AUROC, el AUPRC y la matriz de confusión.

En segundo lugar, la diferencia de prevalencia entre train y validación refuerza la necesidad de analizar el punto de corte de decisión. Un umbral fijo de 0,5 puede no ser el más adecuado para un sistema orientado al cribado de normalidad radiológica.

En tercer lugar, la existencia de estudios con varias imágenes exige definir claramente la unidad de predicción. La evaluación por imagen permite analizar el comportamiento del modelo sobre proyecciones individuales, mientras que la evaluación por estudio se aproxima mejor al proceso de valoración radiológica.

### 5.6 Enfoque de cribado y valor predictivo negativo

El objetivo del trabajo no es desarrollar un sistema de diagnóstico, sino evaluar la capacidad de distintos modelos para identificar estudios radiológicos con alta probabilidad de ser normales. En este contexto, el valor predictivo negativo adquiere especial relevancia.

Un valor predictivo negativo elevado indicaría que, entre los estudios clasificados como normales, la proporción de estudios etiquetados como anormales es baja. Para conseguirlo, será necesario priorizar la sensibilidad para detectar estudios anormales, aceptando un posible aumento de los falsos positivos.

El valor predictivo negativo se calculará en la partición test_final, aplicando el umbral de decisión seleccionado previamente en val_internal. El umbral no se ajustará ni modificará a partir de los resultados obtenidos en test_final. Su interpretación tendrá en cuenta que la proporción de estudios anormales en test_final es del 44,87%. Dado que el valor predictivo negativo depende de esta proporción, los resultados no se extrapolarán directamente a poblaciones con una prevalencia de anormalidad diferente.

No obstante, cualquier interpretación clínica deberá ser prudente. Un falso negativo en un contexto de cribado podría dar lugar a que un estudio anormal recibiera menor prioridad o no fuera revisado con la urgencia adecuada. Por esta razón, el modelo no deberá utilizarse como mecanismo automático de descarte de estudios ni como sustituto de la valoración radiológica profesional.

### 5.7 Limitaciones

El presente trabajo presenta varias limitaciones relacionadas con las etiquetas, la calidad de las imágenes, la evaluación del modelo y la información disponible sobre los pacientes.

En primer lugar, las etiquetas proceden del conjunto de datos y no se ha realizado una revisión independiente de su corrección. La etiqueta positiva agrupa alteraciones de naturaleza diversa y no permite conocer la causa concreta de cada positivo, por lo que no puede interpretarse como una anotación específica de fractura. Además, la etiqueta se asigna por estudio y se traslada a las imágenes que lo componen, sin que ello implique que todas las proyecciones de un estudio positivo muestren individualmente una alteración.

En segundo lugar, aunque se ha realizado una caracterización de las dimensiones, la relación de aspecto, los modos de imagen y las estadísticas de intensidad, esta no constituye una evaluación completa de la calidad técnica o de la utilidad clínica de las imágenes.

La detección automática de posibles anomalías identificó 33 imágenes con alertas, que se revisaron individualmente mediante una visualización sin ajuste de contraste y otra auxiliar con contraste ajustado. Tras la inspección se conservaron 21 imágenes y se excluyeron de los listados de análisis 12 imágenes en las que no se reconoció contenido anatómico. Las exclusiones correspondieron a ocho imágenes de entrenamiento, tres de validación interna y una de test final. Ningún estudio quedó sin imágenes y se mantuvieron las asignaciones de pacientes y las etiquetas originales. El conjunto filtrado quedó compuesto por 39.993 imágenes, agrupadas en 14.656 estudios de 11.967 pacientes. Los archivos originales y los listados previos al filtrado se conservaron sin modificaciones.

Además de la revisión de las imágenes señaladas por las reglas automáticas, se realizó una revisión visual de una muestra estratificada por región anatómica y etiqueta, compuesta por 28 estudios y 71 imágenes seleccionados de forma determinista con la semilla 2026. En todas las imágenes revisadas se reconoció contenido anatómico y no se identificaron problemas técnicos relevantes. Ambas revisiones fueron realizadas por un único revisor, sin evaluación de concordancia entre observadores; por tanto, no permiten descartar completamente problemas en las imágenes no incluidas en las muestras revisadas.

La búsqueda de duplicados exactos y casi-duplicados por contenido se realizó y sus exclusiones se incorporaron a las particiones finales. La ausencia de pacientes compartidos entre particiones, comprobada mediante los identificadores disponibles, no descarta por sí sola la presencia de imágenes duplicadas registradas bajo identificadores diferentes.

En tercer lugar, no se dispone de un conjunto de test externo. El entrenamiento y la validación interna proceden de la partición train original de MURA, mientras que la partición valid original se reserva como test final, con la exclusión por calidad descrita anteriormente. Aunque esta separación permite reservar un conjunto para la evaluación final, todas las particiones proceden del mismo conjunto de datos. Por ello, el rendimiento que se obtenga deberá interpretarse como evidencia sobre MURA y no como una demostración de generalización a otros centros, poblaciones o condiciones de adquisición. Además, los resultados por imagen del test filtrado corresponderán a 3.196 imágenes y no a las 3.197 de la partición original.

Por último, la ausencia de información demográfica y clínica detallada limita la posibilidad de evaluar el rendimiento por subgrupos y de detectar posibles sesgos relacionados con la edad, el sexo, la procedencia o las condiciones clínicas. En consecuencia, incluso un rendimiento favorable en el test final no bastaría para establecer la utilidad clínica del modelo como herramienta de cribado, que requeriría una validación adicional en condiciones representativas de su posible uso.

### 5.8 Trabajo pendiente

Los resultados obtenidos hasta la fecha permiten avanzar hacia las siguientes fases del proyecto:

- Los resultados obtenidos hasta la fecha permiten identificar las siguientes tareas para las siguientes fases del proyecto:

- Consolidar la documentación del pipeline y completar la memoria final.

- Revisar y actualizar la descripción de la metodología, los resultados y las limitaciones conforme se complete la fase experimental.

- Ampliar el análisis de errores con una revisión más sistemática de los falsos negativos por región anatómica.

- Valorar la incorporación de mejoras metodológicas adicionales, como la exploración de arquitecturas más recientes o estrategias de aumento de datos específicas para radiografías.

- Preparar la memoria final, la presentación y los materiales de defensa.

# 6. Conclusiones y trabajos futuros

# 

### 6.1. Conclusiones

Este trabajo ha desarrollado y evaluado un flujo reproducible para la clasificación binaria de radiografías de miembro superior como normales o patológicas, utilizando el conjunto de datos MURA. La etiqueta positiva se ha interpretado como la presencia de cualquier anomalía radiográfica y no como el diagnóstico de una patología concreta. Por ello, los resultados no permiten identificar fracturas, artrosis, material de osteosíntesis ni ninguna otra alteración específica, ni sustituyen la valoración radiológica profesional.

La fase previa al modelado permitió verificar la integridad de los 40.013 archivos incluidos en el inventario, comprobar la legibilidad de las 40.005 imágenes referenciadas, generar metadatos técnicos y construir particiones reproducibles sin compartición de pacientes entre conjuntos. Tras las exclusiones por calidad y duplicidad, el conjunto final quedó compuesto por 39.993 imágenes, 14.656 estudios y 11.967 pacientes.

La selección del umbral se realizó exclusivamente en la partición de validación interna, priorizando una sensibilidad igual o superior al 95% y, entre los umbrales que cumplían este criterio, la mayor especificidad. El umbral seleccionado fue de 0,140 para la CNN sencilla y de 0,032 para DenseNet-169. En la validación interna, ambos modelos alcanzaron una sensibilidad próxima al 95%: 95,2% la CNN sencilla y 95,0% DenseNet-169. Estos umbrales se aplicaron posteriormente, sin reajuste, al conjunto de evaluación final.

En testfinal, DenseNet-169 alcanzó una sensibilidad del 92,4%, una especificidad del 38,9%, un VPN del 86,2% y un F1 de 0,691, con 41 falsos negativos y 404 falsos positivos. La CNN sencilla obtuvo una sensibilidad del 91,6%, una especificidad del 36,6%, un VPN del 84,3% y un F1 de 0,680, con 45 falsos negativos y 419 falsos positivos. La sensibilidad obtenida en el conjunto de evaluación final fue inferior al objetivo del 95% establecido durante la selección del umbral. Este descenso es esperable al trasladar un umbral predefinido desde la partición utilizada para su calibración a un conjunto independiente, sin realizar ninguna optimización adicional. No constituye, por tanto, una desviación del procedimiento, sino una consecuencia de evaluar el punto de operación seleccionado en datos no utilizados para su ajuste.

En el análisis por región anatómica, DenseNet-169 obtuvo mejores resultados que la CNN sencilla en AUROC y AUPRC en las siete regiones consideradas, tanto en validación interna como en testfinal. Las regiones de mano y hombro mostraron un rendimiento relativamente menor, mientras que en muñeca ambos modelos alcanzaron una AUROC similar de 0,877 en testfinal.

La selección del umbral se realizó exclusivamente en la partición de validación interna, priorizando una sensibilidad igual o superior al 95% y, entre los umbrales que cumplían este criterio, la mayor especificidad. El umbral seleccionado fue de 0,140 para la CNN sencilla y de 0,032 para DenseNet-169. Estos umbrales se aplicaron posteriormente, sin reajuste, al conjunto de evaluación final.

En testfinal, DenseNet-169 alcanzó una sensibilidad del 92,4%, una especificidad del 38,9%, un VPN del 86,2% y un F1 de 0,691, con 41 falsos negativos y 404 falsos positivos. La CNN sencilla obtuvo una sensibilidad del 91,6%, una especificidad del 36,6%, un VPN del 84,3% y un F1 de 0,680, con 45 falsos negativos y 419 falsos positivos. La sensibilidad final fue inferior al objetivo del 95% establecido durante la selección del umbral, descenso esperable al trasladar el punto de corte desde la validación interna a un conjunto independiente.

La especificidad relativamente baja refleja la estrategia adoptada, orientada a reducir el número de estudios patológicos clasificados incorrectamente como normales. En un escenario de cribado, esta decisión conlleva un número elevado de falsos positivos, que requerirían revisión posterior por un profesional sanitario. El VPN obtenido debe interpretarse teniendo en cuenta que la prevalencia de estudios patológicos en testfinal fue del 44,87%; por tanto, no es extrapolable directamente a poblaciones con una prevalencia distinta.

En conjunto, los resultados apoyan la hipótesis de que la transferencia de aprendizaje mejora la capacidad discriminativa respecto a una CNN entrenada desde cero. DenseNet-169 se seleccionó como modelo principal por su mejor rendimiento global y por región anatómica. No obstante, los resultados corresponden a una evaluación interna sobre MURA y no permiten establecer una generalización clínica, una utilidad diagnóstica ni un rendimiento en poblaciones, centros o dispositivos diferentes de los utilizados en el entrenamiento.

### 6.2. Líneas de futuro

La principal línea de trabajo futuro consiste en realizar una validación externa del modelo en un conjunto de datos procedente de un centro, población, dispositivo o periodo temporal distinto de los utilizados en este trabajo. Aunque la partición testfinal no se empleó para ajustar el modelo ni para seleccionar el umbral, todas las particiones proceden del conjunto MURA. Por ello, los resultados deben interpretarse como evidencia experimental sobre este conjunto de datos y no como una demostración de generalización a otros contextos clínicos.

Sería conveniente analizar la calibración de las probabilidades generadas por los modelos. Un buen rendimiento discriminativo, medido mediante AUROC o AUPRC, no garantiza que las probabilidades reflejen adecuadamente el riesgo real de anomalía radiográfica. La evaluación de la calibración permitiría valorar si las probabilidades pueden utilizarse de forma más fiable en un escenario de cribado y facilitar la interpretación del umbral de decisión.

El análisis de errores podría ampliarse mediante una revisión más sistemática de los falsos negativos y falsos positivos, estratificada por región anatómica, tipo de proyección, calidad técnica de la imagen y características del estudio. En testfinal, la CNN sencilla generó 45 falsos negativos y DenseNet-169, 41; además, 16 estudios patológicos fueron clasificados como normales por ambos modelos. La revisión cualitativa inicial sugirió que una parte de estos casos correspondía a imágenes de calidad limitada o hallazgos poco evidentes, aunque también se identificaron alteraciones visualmente reconocibles.

También sería relevante comparar estrategias de agregación alternativas para la evaluación por estudio. En este trabajo, la probabilidad global de cada estudio se obtuvo como la media de las probabilidades de sus imágenes. La comparación con otras estrategias, como el máximo, permitiría valorar cuál se ajusta mejor al objetivo de identificar estudios con alta probabilidad de normalidad.

Otra línea de mejora consiste en explorar resoluciones de entrada superiores a 224 × 224 píxeles y estrategias de normalización alternativas. La resolución empleada se seleccionó para compatibilizar el pipeline con arquitecturas preentrenadas en ImageNet y equilibrar calidad de imagen, consumo de memoria y tiempo de entrenamiento.

Dado que el rendimiento varió entre regiones anatómicas, podría evaluarse el entrenamiento de modelos específicos por región o la incorporación de la región como información complementaria al modelo. Esta estrategia podría mejorar el rendimiento en las regiones con resultados relativamente menores, como mano y hombro, aunque requeriría suficiente volumen de datos por región y una evaluación cuidadosa para evitar sobreajuste.

Finalmente, la exploración de etiquetas clínicas más específicas, como fractura, artrosis o presencia de material de osteosíntesis, requeriría anotaciones adicionales y plantearía un problema distinto del abordado en este trabajo. La clasificación binaria normal-patológica no permite atribuir una causa concreta a la etiqueta positiva ni realizar un diagnóstico diferencial.

### 6.3. Seguimiento de la planificación

La planificación prevista se ha cumplido en sus fases principales. Se completaron la auditoría técnica del conjunto de datos, la verificación de integridad, la generación de metadatos, el diseño de particiones reproducibles, el preprocesamiento, el aumento de datos, la prueba piloto en RunPod y el entrenamiento de los modelos.

Se entrenaron una CNN sencilla desde cero, como modelo de referencia, y una DenseNet-169 preentrenada en ImageNet, como modelo basado en transferencia de aprendizaje. Durante los entrenamientos se registraron las curvas de pérdida y validación, las métricas por época, los checkpoints de los mejores modelos y las predicciones generadas sobre el conjunto de evaluación final.

Posteriormente, se completaron la evaluación por estudio, la selección del umbral de decisión en la validación interna, la aplicación de dicho umbral a testfinal, el cálculo de métricas globales y por región anatómica, la generación de curvas ROC y de precisión-recall, el cálculo de intervalos de confianza mediante bootstrap y el análisis de errores.

La ejecución se realizó en RunPod mediante una instancia GPU NVIDIA RTX PRO 6000 Blackwell Server Edition MIG 1g.24gb, con PyTorch 2.8.0+cu128 y torchvision 0.23.0+cu128. Se mantuvo la elección inicial de Python y PyTorch, y el entorno se documentó mediante archivos de configuración de Conda y control de versiones con Git.

No se identificaron desviaciones metodológicas relevantes respecto a la planificación inicial. La estrategia de partición por paciente, el uso de una validación interna para la selección de modelos y umbrales, y la reserva de la partición valid original como conjunto de evaluación final permitieron reducir el riesgo de fuga de información y mantener la separación entre las fases de ajuste y evaluación.

El principal riesgo identificado, el coste computacional asociado al entrenamiento con GPU, se mitigó mediante la realización previa de una prueba piloto y el uso de una instancia GPU bajo demanda en RunPod. La falta de validación externa no se resolvió dentro del alcance del trabajo, pero se documentó como una limitación y se planteó como la principal línea de trabajo futuro.

Las tareas restantes se centran en la consolidación final de la documentación, la revisión de la coherencia entre metodología, resultados, discusión y conclusiones, y la preparación de la memoria final y los materiales de defensa.

# 7. Glosario

**AUROC:** área bajo la curva ROC. Mide la capacidad de discriminación del modelo para diferentes umbrales.

**AUPRC:** área bajo la curva precisión-recall.

**Balanced accuracy:** media de la sensibilidad y la especificidad.

**Checkpoint:** estado guardado del modelo durante o después del entrenamiento.

**CNN:** red neuronal convolucional.

**CUDA:** plataforma de NVIDIA para ejecutar cálculos en GPU.

**Estudio radiográfico:** conjunto de una o varias imágenes asociadas a una misma exploración.

**F1:** media armónica de precisión y sensibilidad.

**GPU:** unidad de procesamiento gráfico utilizada para acelerar cálculos paralelos.

**MD5:** función hash utilizada en este proyecto para comprobar la integridad de archivos.

**Normal:** etiqueta asignada a los estudios o imágenes identificados originalmente como negative.

**Patológica:** etiqueta asignada a los estudios o imágenes identificados originalmente como positive.

**Transferencia de aprendizaje:** reutilización de un modelo previamente entrenado para resolver una tarea relacionada.

# 8. Bibliografía

## 

1.  Litjens, G., Kooi, T., Bejnordi, B. E., Setio, A. A. A., Ciompi, F., Ghafoorian, M., van der Laak, J. A. W. M., van Ginneken, B. y Sánchez, C. I. (2017). *A survey on deep learning in medical image analysis*. **Medical Image Analysis**, 42, 60--88. <https://doi.org/10.1016/j.media.2017.07.005>

2.  Annarumma, M., Witmer, A. J., Lee, E., Poles, J., Raut, A., Parikh, A., et al. (2019). *Automated Triaging of Adult Chest Radiographs with Deep Artificial Neural Networks*. **Radiology: Artificial Intelligence**, 1(4), 180091. <https://doi.org/10.1148/ryai.2019180091>

3.  Rajpurkar, P., Irvin, J., Bagul, A., Ding, D., Duan, T., Mehta, H., et al. (2017). *MURA: Large Dataset for Abnormality Detection in Musculoskeletal Radiographs*. **arXiv:1712.06957**. <https://arxiv.org/abs/1712.06957>

4.  Nabulsi, Z., Sellergren, A., Jamshy, S., Lau, C., Santos, E., Kiraly, A. P., et al. (2021). Deep learning for distinguishing normal versus abnormal chest radiographs and generalization to two unseen diseases tuberculosis and COVID-19. Scientific Reports, 11, 15523. https://doi.org/10.1038/s41598-021-93967-2

5.  LeCun, Y., Bengio, Y. y Hinton, G. (2015). *Deep learning*. **Nature**, 521(7553), 436--444. <https://doi.org/10.1038/nature14539>

6.  Pan, S. J. y Yang, Q. (2010). *A Survey on Transfer Learning*. **IEEE Transactions on Knowledge and Data Engineering**, 22(10), 1345--1359. <https://doi.org/10.1109/TKDE.2009.191>

7.  He, K., Zhang, X., Ren, S. y Sun, J. (2016). *Deep Residual Learning for Image Recognition*. En **Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)**, 770--778. <https://doi.org/10.1109/CVPR.2016.90>

8.  Huang, G., Liu, Z., van der Maaten, L. y Weinberger, K. Q. (2017). *Densely Connected Convolutional Networks*. En **Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)**, 4700--4708. <https://doi.org/10.1109/CVPR.2017.243>

9.  Tan, M. y Le, Q. V. (2019). *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks*. En **Proceedings of the 36th International Conference on Machine Learning (ICML)**, 6105--6114.

10. Saito, T. y Rehmsmeier, M. (2015). *The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets*. **PLOS ONE**, 10(3), e0118432. <https://doi.org/10.1371/journal.pone.0118432>

11. Guo, C., Pleiss, G., Sun, Y. y Weinberger, K. Q. (2017). *On Calibration of Modern Neural Networks*. En **Proceedings of the 34th International Conference on Machine Learning (ICML)**, 1321--1330.

12. Topol, E. J. (2019). *High-performance medicine: the convergence of human and artificial intelligence*. **Nature Medicine**, 25(1), 44--56. <https://doi.org/10.1038/s41591-018-0300-7>

13. Thian, Y. L., Li, Y., Jagmohan, P., Sia, D., Chan, V. E. Y. y Tan, R. T. (2019). *Convolutional Neural Networks for Automated Fracture Detection and Localization on Wrist Radiographs*. **Radiology: Artificial Intelligence**, 1(1), e180001. <https://doi.org/10.1148/ryai.2019180001>

14. Bressem, K. K., Adams, L. C., Erxleben, C., Hamm, B., Niehues, S. M. y Vahldiek, J. L. (2020). *Comparing different deep learning architectures for classification of chest radiographs*. **Scientific Reports**, 10, 13590. <https://doi.org/10.1038/s41598-020-70479-z>

# 9. Anexos

### Anexo 1. Repositorio de código

El código utilizado para la preparación de los datos, la auditoría de imágenes, la construcción de las particiones, el entrenamiento de los modelos, la evaluación y el análisis de errores está disponible en el siguiente repositorio:

<https://github.com/pofenas/TFM.git>

El repositorio corresponde a la versión del proyecto entregada para su evaluación. Incluye los scripts organizados en la carpeta Scripts/, los manifiestos y archivos de control de las particiones en Data/, y los resultados generados por el pipeline en Results/.

El catálogo de scripts se encuentra en Scripts/catalogo_scripts.csv. Este archivo documenta, para cada script, su fase, propósito, entradas, salidas, comando de ejecución, notas relevantes y decisión de conservación. El catálogo utiliza el tabulador {Tab} como delimitador de campo para evitar colisiones con las comas empleadas en las descripciones.

### Anexo 2. Configuración del entorno

La configuración del entorno de ejecución se encuentra en el repositorio, en el archivo environment.yml. Este archivo especifica las versiones de Python y de las principales dependencias utilizadas para la preparación de los datos, el entrenamiento y la evaluación de los modelos.

### Anexo 3. Hiperparámetros y configuración de entrenamiento

Los hiperparámetros y la configuración utilizada en los experimentos se registran en los archivos de configuración y en los manifiestos generados durante el entrenamiento, disponibles en el repositorio. Entre ellos se incluyen la semilla aleatoria, el tamaño de lote, la tasa de aprendizaje, el optimizador, el número de épocas, los criterios de parada temprana, las transformaciones de aumento de datos y el criterio de selección del umbral.

### Anexo 4. Resultados complementarios

Los resultados complementarios generados durante la evaluación se encuentran en el repositorio, en la carpeta Results/. Entre ellos se incluyen las predicciones por imagen y por estudio, las métricas globales y por región, las curvas ROC y precision-recall, las matrices de confusión, los intervalos de confianza obtenidos por bootstrap y los archivos utilizados en el análisis de falsos negativos.

No se incluyen en los anexos imágenes radiográficas cuya redistribución no esté permitida ni información que permita identificar a pacientes individuales.
