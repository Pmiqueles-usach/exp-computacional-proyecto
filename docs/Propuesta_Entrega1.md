---
title: "Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis clásico"
subtitle: "Experimentación Computacional, Módulo 3, Entrega 1: proyecto, hipótesis y planificación"
date: "Noviembre 2026"
lang: es
---

**Dataset (Kaggle):** <https://www.kaggle.com/datasets/micscodes/dresden-image-database>
**Paper original del dataset:** <https://doi.org/10.1145/1774088.1774427>

# 1. Antecedentes del proyecto

## 1.1 Problema

El estegoanálisis busca detectar si una imagen contiene un mensaje oculto. Los detectores, tanto los
clásicos (características hechas a mano y un clasificador) como las CNN, se entrenan con imágenes de
una o pocas fuentes. Al desplegarlos, las imágenes vienen de cámaras y procesos distintos. Este
desajuste entre las fuentes de entrenamiento y de prueba se llama **Cover Source Mismatch (CSM)**. Es
una de las principales causas por las que un detector que funciona en laboratorio falla en la práctica
(Kodovský, Sedighi & Fridrich, 2014; Giboulot, Cogranne & Bas, 2018).

En un contexto de prevención de exfiltración de datos, el detector debe operar con imágenes de modelos
de cámara que nunca vio. Reentrenarlo para cada fuente no es viable. Interesan entonces correcciones
**sin reentrenamiento** que se apliquen a la imagen o a sus características en el momento de la prueba.

## 1.2 Proyecto base en Kaggle

- **Datos:** Dresden Image Database (Gloe & Böhme, 2010), publicado en Kaggle
  (<https://www.kaggle.com/datasets/micscodes/dresden-image-database>). Contiene imágenes JPEG de
  decenas de cámaras, con varios dispositivos por modelo. Paper original: <https://doi.org/10.1145/1774088.1774427>.
- **Solución conocida:** el estegoanálisis clásico con características SPAM (Pevný, Bas & Fridrich,
  2010) o modelos ricos (Fridrich & Kodovský, 2012) y el ensemble FLD (Kodovský, Fridrich & Holub,
  2012). Es el método de referencia "resuelto" para inserción ±1 en el dominio espacial, cuando la
  fuente de entrenamiento y la de prueba coinciden.

## 1.3 Vínculo con la investigación doctoral

En la tesis (Guided-SRNet bajo CSM, Dresden: Kodak M1063 → Fujifilm J50) se observó lo siguiente:

1. Con inserción adaptativa y payload bajo, el cambio de **modelo** de cámara hace caer la BACC entre
   12 y 22 pp. El cambio de **dispositivo** del mismo modelo no la hace caer. El error se debe casi
   todo a falsas alarmas.
2. Recomprimir en JPEG la imagen de la cámara no vista antes de evaluar, sin reentrenar, mejoró
   SRNet en +9 a +15 pp a 0.4 bpp. La ganancia no fue específica de la tabla de la cámara de
   entrenamiento, y a 0.1 bpp ninguna transformación ayudó.

Esas observaciones tienen dos limitaciones: provienen de **un solo par de cámaras** y de **una sola
familia de detector** (CNN). Este proyecto pregunta si el fenómeno es general. Usa un detector clásico,
barato y reproducible en Colab, y evalúa 9 cámaras no vistas en lugar de una. El resultado alimenta la
etapa 3 de la arquitectura en cascada de la tesis (normalización según la fuente).

# 2. Objetivo de la experimentación

Medir, en un diseño *leave-camera-out*, si dos familias de normalización sin reentrenamiento reducen la
pérdida por CSM de un detector clásico entrenado con una sola cámara. Las dos familias son:
(a) **a nivel imagen**, la recompresión JPEG a calidad fija o con la tabla de la cámara fuente;
(b) **a nivel características**, la alineación CORAL de segundo orden con imágenes de prueba sin
etiqueta (Sun, Feng & Saenko, 2016), el análogo clásico de AdaBN. El objetivo incluye caracterizar si
el efecto depende del payload.

# 3. Pregunta de investigación

> **PI.** En un detector SPAM + ensemble FLD entrenado sólo con Kodak M1063, ¿normalizar la portadora
> de una cámara no vista mediante recompresión JPEG reduce la pérdida por CSM sin reentrenar? ¿Esa
> reducción se debe a la similitud con la fuente de entrenamiento o a un efecto genérico de la
> compresión? ¿Cambia con el payload?

Lo que **no** se pregunta: que el CSM degrade la detección ya está establecido en la literatura y en la
tesis. Aquí funciona sólo como verificación de manipulación (control Kodak frente a cámaras no vistas).

# 4. Argumentos de plausibilidad

1. **Mecanismo.** La inserción ±1 agrega un ruido independiente de varianza β. SPAM modela la
   dependencia local entre píxeles vecinos. Las cámaras difieren en su ruido de sensor, su
   procesamiento y su tabla JPEG, y por eso producen portadoras con estadísticas SPAM distintas, que
   el detector confunde con stego (falsas alarmas). Recomprimir con una tabla fija reemplaza la huella
   de cuantización propia de cada cámara por una común y suaviza el ruido de alta frecuencia. Así se
   reduce la variabilidad entre fuentes de la portadora, mientras el mensaje se inserta después y no se
   atenúa.
2. **Evidencia previa propia.** Con SRNet, la recompresión mejoró el test ciego a 0.4 bpp (tesis,
   paper 2 en curso).
3. **Literatura.** Las estrategias de mitigación del CSM (Kodovský et al., 2014; Lubenko & Ker, 2012)
   y la adaptación de dominio por alineación de momentos (CORAL; AdaBN, Li et al., 2016) reducen el
   desplazamiento entre dominios sin etiquetas del dominio objetivo.
4. **Piloto con datos reales (sección 8).** Ya se observa una brecha CSM heterogénea, dominada por
   falsas alarmas, y cambios de BACC de varios puntos entre condiciones.

# 5. Hipótesis (preregistradas, falsables)

Unidad de análisis: **la cámara no vista** (n = 9), con la BACC promediada sobre 10 semillas. Las
semillas dentro de una cámara no son independientes. Se usa α = 0.05 y la corrección de Holm sobre
H1–H3.

| | Hipótesis alternativa | H0 (se rechaza si…) | Prueba |
|---|---|---|---|
| **H1** | Con β = 0.1, recomprimir la portadora a JPEG Q85 **aumenta** la BACC frente a no normalizar | mediana de Δ ≤ 0 | Wilcoxon de rangos con signo exacto, unilateral; efecto r biserial; IC bootstrap de Δ |
| **H2** | La ganancia **no es específica de la fuente**: la tabla de cuantización Kodak (media 13.8 ≈ IJG Q87) y la tabla estándar Q85 dan BACC equivalentes (± 2 pp) | \|Δ\| ≥ 2 pp | TOST pareado (equivalencia) |
| **H3** | La ganancia de Q85 **crece con el payload** (β = 0.05 < 0.1 < 0.4) | sin tendencia ordenada | Prueba de tendencia de Page |

**Criterios de falsación.** H1 se descarta si la recompresión no mejora o empeora la BACC en la
mayoría de las cámaras. H2 se descarta si la tabla Kodak supera a Q85 en más de 2 pp (habría
especificidad de fuente). H3 se descarta si la ganancia no es mayor a payload alto o se invierte.

**Exploratorio** (sin corrección, se informa como tal):

- Friedman entre las 6 condiciones con comparaciones contra "ninguna" (Holm).
- Dosis-respuesta en Q (95 > 85 > 75).
- CORAL frente a la recompresión.
- Modelo lineal mixto BACC ~ condición + (1 | cámara) usando todas las semillas.
- Robustez con un segundo detector (regresión logística).

# 6. Diseño experimental

## 6.1 Variables

| Tipo | Variable | Niveles |
|---|---|---|
| Independiente 1 | Normalización de la prueba | ninguna, JPEG Q95, Q85, Q75, JPEG tabla Kodak, CORAL |
| Independiente 2 | Tasa de cambio ±1 (β) | 0.4 (≈ 0.8 bpp), 0.1, 0.05 |
| Bloque | Dominio de prueba | 9 modelos de cámara no vistos (+ control Kodak dispositivos 3–4) |
| Réplica | Semilla | 10 (muestra de entrenamiento, clave de inserción, subespacios FLD) |
| Dependiente principal | BACC con umbral fijo de entrenamiento | — |
| Dependientes secundarias | FPR (falsas alarmas), FNR, AUC | — |
| Controladas | Detector (SPAM 686-D + ensemble FLD, L = 51, d_sub = 200), n_train = 1,000 + 1,000, tamaño 256×256 en gris | — |

## 6.2 Protocolo

1. Subconjunto Dresden: 5,167 portadoras de 10 modelos, en escala de grises, reescaladas con LANCZOS
   a 256×256 (mismo preprocesamiento de la tesis).
2. **Entrenamiento:** 1,000 portadoras Kodak (dispositivos 0–2) y sus stego ±1, por semilla. El
   detector no se vuelve a entrenar.
3. **Prueba por dominio:** cada portadora se normaliza según la condición. Después se inserta ±1 con
   la clave de la semilla (el stego nunca se convierte). Se extraen las características SPAM y se
   evalúa con el umbral de entrenamiento. Para CORAL, las características de prueba (portadoras y
   stego mezclados, sin etiqueta) se alinean con la covarianza de la fuente.
4. Se generan 10 × 3 × 6 × 10 = **1,800 evaluaciones** en `results/metrics_summary.csv`.

## 6.3 Amenazas a la validez y controles

- **Interna.**
  - Las etiquetas de prueba nunca se usan para ajustar nada, ni siquiera el umbral o CORAL.
  - La condición "ninguna" usa el mismo procedimiento de inserción, así que Δ aísla el efecto de la
    normalización.
  - El control Kodak 3–4 separa el cambio de dispositivo del cambio de modelo.
- **Estadística.**
  - n = 9 cámaras: el p mínimo del Wilcoxon exacto unilateral es 1/512, suficiente para α = 0.05.
  - Se informan tamaños de efecto e IC, no sólo p.
  - El modelo mixto con 90 observaciones por condición complementa el análisis.
- **Externa.**
  - Inserción ±1 no adaptativa: es una simplificación respecto de S-UNIWARD, pendiente como extensión.
  - Dresden es pequeño y está en dominio espacial reescalado.
  - Las cámaras Agfa tienen entre 169 y 372 imágenes.
- **De constructo.** Además de la BACC se informa la FPR, porque en la red la prevalencia de stego es
  baja y las falsas alarmas son el costo operativo.

# 7. Estrategia de operacionalización

- **Repositorio GitHub + Colab** con la estructura del curso (`notebooks/`, `src/`, `results/`).
  "Run All" funciona desde una cuenta externa: el notebook clona el repositorio y descarga el
  subconjunto (ZIP público, gdown).
- **Código eficiente:**
  - SPAM compilado con **numba** (`nogil`, ~1 ms por imagen).
  - Inserción ±1 vectorizada con **broadcasting** de numpy.
  - Extracción paralela con **Dask** (`dask.bag` y `distributed.Client`).
  - Ensemble FLD con álgebra matricial.
  - IC bootstrap con 10,000 remuestras vectorizadas.
- **Pruebas:** `src/stats_tests.py` (Wilcoxon, t pareado, TOST, Friedman, Page, Holm, bootstrap,
  modelo mixto) y `src/analisis.py`, que aplica exactamente las pruebas preregistradas.

# 8. Resultados piloto (PoC inicial con datos reales)

Piloto con 3 semillas, conjuntos de prueba completos y 1,000 imágenes de entrenamiento: ver
`results/piloto_3semillas.csv`. Los valores se resumen en la presentación. Este piloto **no** reemplaza
la corrida confirmatoria de 10 semillas: sirve para comprobar que el código funciona y que el diseño es
plausible.

Configuración: semillas 0–2, 1,000 + 1,000 imágenes Kodak de entrenamiento y todos los dominios de
prueba. Tiempo: 212 s en CPU local, por lo que la corrida de 10 semillas toma unos 12 minutos.

**BACC media de las 9 cámaras no vistas:**

| β | ninguna | Q95 | Q85 | Q75 | tabla Kodak | CORAL |
|---|---|---|---|---|---|---|
| 0.4 | 0.922 | 0.953 | 0.987 | 0.996 | 0.992 | 0.963 |
| 0.1 | 0.842 | 0.861 | 0.922 | 0.925 | 0.905 | 0.901 |
| 0.05 | 0.740 | 0.724 | 0.774 | 0.780 | 0.786 | 0.842 |

**Brecha CSM (verificación de manipulación).** Con β = 0.1, el control Kodak (dispositivos 3–4)
alcanza 0.989, frente a 0.842 de media en las no vistas (mínimo 0.501 en Canon Ixus55). La brecha es
heterogénea: Canon Ixus55, Agfa DC-733s y Pentax W60 concentran la pérdida, y Nikon D70/D70s y Agfa
Sensor530s casi no pierden. El error es sobre todo FPR, como con SRNet en la tesis.

**Observaciones que ajustan el diseño:**

1. **H1 (piloto).** Con β = 0.1 la mediana de Δ es +1.8 pp y la media +8.0 pp (IC bootstrap 95 %
   [+0.8, +17.3] pp), con p = 0.082. La ganancia se concentra en las cámaras con brecha. No se afirma
   nada a partir del piloto: la corrida confirmatoria usa semillas nuevas (100–109).
2. **Compromiso.** Con β = 0.1, Q85 baja la BACC en las cámaras sin brecha (Nikon D70: 0.966 → 0.940;
   Nikon D70s: 0.985 → 0.946). Normalizar todo por igual no es gratis. Esto motiva normalizar según la
   fuente (etapa 3 de la arquitectura en cascada de la tesis). Se agrega como análisis exploratorio:
   Spearman entre la brecha inicial y la ganancia, con ρ = 0.98 en el piloto. **Advertencia:** la
   brecha y Δ comparten el término BACC(ninguna), así que parte de esa correlación es acoplamiento
   matemático y efecto techo. Se interpretará junto con el signo de Δ en las cámaras sin brecha.
3. **Especificidad.** La tabla Kodak empeora Fujifilm J50 (0.886 → 0.747 con β = 0.1), mientras Q85
   la mejora (0.947). Por eso H2 (equivalencia tabla Kodak ≈ Q85) no es trivial y podría rechazarse.
4. **β = 0.05.** Q95 empeora (0.724 < 0.740) y CORAL pasa a ser la mejor condición (0.842). Esto es
   coherente con H3: la recompresión pierde utilidad a payload bajo.

# 9. Plan de trabajo

| Semana | Entrega | Actividades |
|---|---|---|
| 17–24 nov | **E1**: proyecto | Propuesta, hipótesis preregistradas, piloto. Confirmar el tema con el profesor por correo antes del martes |
| 25 nov – 01 dic | **E2**: PoC | Publicar el repositorio en GitHub y el ZIP público. `01_PoC_preliminar.ipynb` en Colab con "Run All" desde una cuenta externa. Medir tiempos |
| 02 – 08 dic | **E3**: avance + reporte parcial | Corrida completa (10 semillas). `02_experimentos_hipotesis.ipynb`: H1–H3 con Holm, Friedman y modelo mixto. Reporte parcial |
| 09 – 15 dic | **E4**: final | Robustez (regresión logística, sensibilidad a n_train y Q), dosis-respuesta, figuras, reporte final y `03_prototipo_final.ipynb` |

# Referencias

- T. Gloe and R. Böhme, "The 'Dresden Image Database' for benchmarking digital image forensics," *Proc. ACM SAC*, 2010, pp. 1584–1590.
- T. Pevný, P. Bas and J. Fridrich, "Steganalysis by subtractive pixel adjacency matrix," *IEEE Trans. Inf. Forensics Security*, 5(2), 2010.
- J. Fridrich and J. Kodovský, "Rich models for steganalysis of digital images," *IEEE Trans. Inf. Forensics Security*, 7(3), 2012.
- J. Kodovský, J. Fridrich and V. Holub, "Ensemble classifiers for steganalysis of digital media," *IEEE Trans. Inf. Forensics Security*, 7(2), 2012.
- J. Kodovský, V. Sedighi and J. Fridrich, "Study of cover source mismatch in steganalysis and ways to mitigate its impact," *Proc. SPIE 9028, Media Watermarking, Security, and Forensics*, 2014.
- I. Lubenko and A. D. Ker, "Steganalysis with mismatched covers: Do simple classifiers help?," *Proc. ACM MM&Sec*, 2012.
- Q. Giboulot, R. Cogranne and P. Bas, "Steganalysis into the wild: How to define a source?," *Electronic Imaging, Media Watermarking, Security, and Forensics*, 2018.
- B. Sun, J. Feng and K. Saenko, "Return of frustratingly easy domain adaptation," *Proc. AAAI*, 2016.
- Y. Li, N. Wang, J. Shi, J. Liu and X. Hou, "Revisiting batch normalization for practical domain adaptation," *arXiv:1603.04779*, 2016.
- M. Boroumand, M. Chen and J. Fridrich, "Deep residual network for steganalysis of digital images," *IEEE Trans. Inf. Forensics Security*, 14(5), 2019.
