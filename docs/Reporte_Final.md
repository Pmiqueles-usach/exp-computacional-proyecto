---
title: "Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis clásico"
subtitle: "Experimentación Computacional, Módulo 3 — Reporte final (Entregas 1–4)"
date: "Diciembre 2026"
lang: es
---

**Repositorio (código + Colab):** <https://github.com/Pmiqueles-usach/exp-computacional-proyecto>
**Dataset (Kaggle):** <https://www.kaggle.com/datasets/micscodes/dresden-image-database>

---

## Resumen

Un detector de esteganografía entrenado con una sola cámara pierde acierto al evaluarse en cámaras que
nunca vio: el *Cover Source Mismatch* (CSM). Este proyecto mide, en un diseño *leave-camera-out* sobre la base
Dresden, si **normalizar la imagen de prueba sin reentrenar** reduce esa pérdida —al detectar esteganografía
**LSB ±1 no adaptativa**— en un detector clásico (SPAM 686-D + ensemble FLD) entrenado solo con Kodak M1063 y
evaluado en 9 modelos de cámara no vistos.

La corrida confirmatoria (10 semillas, 1.800 evaluaciones) muestra que la normalización **mejora el acierto en
promedio (+8,4 pp con JPEG Q85, β = 0,1)**, pero las tres hipótesis preregistradas **no alcanzan significancia
tras Holm**, porque el efecto es **heterogéneo**: ayuda mucho donde hay brecha y perjudica a las cámaras bien
emparejadas. A partir de ese hallazgo se construye el entregable final: un **prototipo de normalización según
la fuente** que decide cámara por cámara, sin reentrenar y sin etiquetas, usando la distancia de las
características a la fuente. El prototipo alcanza casi el **oráculo** (93,3 % vs 93,4 %) y, sobre todo, es
**seguro**: no daña las cámaras que ya funcionaban. El fenómeno es robusto a un segundo detector, a la calidad
de compresión (dosis-respuesta) y al tamaño de entrenamiento.

---

## 1. Problema y pregunta de investigación

El estegoanálisis detecta si una imagen esconde un mensaje. Los detectores se entrenan con una o pocas fuentes,
pero en despliegue las imágenes vienen de cámaras y procesos distintos. Ese desajuste (CSM) es una causa
principal de que un detector de laboratorio falle en la práctica. Reentrenar por cada fuente no es viable;
interesan correcciones **sin reentrenamiento**, aplicadas a la imagen o a sus características en el momento de
la prueba.

> **PI.** En un detector SPAM + ensemble FLD entrenado solo con Kodak M1063, ¿normalizar la portadora de una
> cámara no vista mediante recompresión JPEG reduce la pérdida por CSM sin reentrenar, al detectar esteganografía
> creada con el algoritmo **LSB ±1 no adaptativo**? ¿La reducción se debe a
> la similitud con la fuente o a un efecto genérico de la compresión? ¿Cambia con el payload?

El vínculo con la tesis doctoral (Guided-SRNet bajo CSM) es directo: la tesis observó, en un solo par de
cámaras y con una CNN, que recomprimir en JPEG mejora el test ciego sin reentrenar. Este proyecto pregunta si
el fenómeno **generaliza** a un detector clásico y a 9 cámaras, y alimenta la etapa 3 de la arquitectura en
cascada de la tesis (normalización según la fuente).

## 2. Hipótesis preregistradas

Unidad de análisis: **la cámara no vista** (n = 9), con la BACC promediada sobre 10 semillas. α = 0,05 con
corrección de Holm sobre H1–H3. Preinscritas en la Entrega 1, **antes** de ver los datos confirmatorios.

| | Hipótesis alternativa | Prueba |
|---|---|---|
| **H1** | Con β = 0,1, recomprimir a JPEG Q85 **aumenta** la BACC en la detección del stego LSB ±1, frente a no normalizar | Wilcoxon pareado unilateral |
| **H2** | La ganancia **no es específica de la fuente**: tabla Kodak ≈ Q85 (± 2 pp) | TOST (equivalencia) |
| **H3** | La ganancia de Q85 **crece con el payload** (0,05 < 0,1 < 0,4) | Tendencia de Page |

## 3. Diseño experimental

- **Datos:** subconjunto Dresden de 5.167 portadoras en gris 256×256 (LANCZOS), 10 modelos de cámara.
- **Entrenamiento:** 1.000 portadoras Kodak M1063 (dispositivos 0–2) y sus stego ±1. El detector **no** se
  reentrena.
- **Control:** Kodak dispositivos 3–4 (mismo modelo, aparato distinto): aísla el cambio de dispositivo del
  cambio de modelo.
- **Prueba:** cada portadora de los 9 modelos no vistos se **normaliza** según la condición y recién después se
  inserta el mensaje con **LSB matching ±1** (inserción no adaptativa; no S-UNIWARD/WOW; recomprimir el stego lo
  dañaría, por eso se normaliza antes). Se extraen las características SPAM y se evalúa con el
  umbral de entrenamiento. Para CORAL, las características de prueba (sin etiqueta) se alinean con la covarianza
  de la fuente.
- **Factores:** normalización {ninguna, JPEG Q95/Q85/Q75, tabla Kodak, CORAL} × payload β {0,4, 0,1, 0,05} ×
  10 dominios × 10 semillas = **1.800 evaluaciones** (`results/metrics_summary.csv`).
- **Métricas:** BACC (principal), FPR, FNR, AUC.
- **Eficiencia:** SPAM compilado con numba (`nogil`, ~1 ms/imagen), inserción ±1 vectorizada, extracción
  paralela con Dask (hilos), IC bootstrap de 10.000 remuestras. Corrida completa: **630 s (~10,5 min)** en
  equipo local.

## 4. Resultados confirmatorios (Entrega 3)

**Verificación de manipulación — la brecha CSM existe.** Con β = 0,1, el control Kodak alcanza 98,9 % de BACC,
frente a 84,3 % de media en las 9 cámaras no vistas (mínimo 50 %, azar). La brecha es **heterogénea**: Canon
Ixus55, Pentax W60 y Agfa DC-733s concentran la pérdida (con FPR cercana a 1: casi todas las portadoras
limpias se marcan como stego), mientras las Nikon casi no pierden. El error es sobre todo falsas alarmas, como
con SRNet en la tesis.

**Hipótesis preregistradas (Holm).** Ninguna alcanza significancia:

| | Resultado (n = 9) | p (Wilcoxon/TOST/Page) | p (Holm) | Veredicto |
|---|---|---|---|---|
| **H1** | media Δ **+8,4 pp**, mediana +1,9; IC95 bootstrap **[+1,0, +17,9] pp**; r = 0,56 | 0,082 | 0,246 | No se confirma |
| **H2** | tabla Kodak − Q85 = −1,8 pp | 0,474 | 0,474 | No concluyente |
| **H3** | Page L = 114; Δ por β: 4,1 → 8,4 → 6,6 pp (no monótona) | 0,099 | 0,246 | No se confirma |

**Interpretación (el hallazgo central).** Conviene precisar que **no confirmar no es rechazar**: no rechazar la
hipótesis nula indica falta de evidencia suficiente bajo el umbral exigente, no prueba de que el efecto sea nulo
(ausencia de prueba, no prueba de ausencia). De hecho, la señal de H1 es real y grande en promedio (IC que
excluye el cero, efecto grande), pero el test por cámara no la declara significativa porque el efecto es **heterogéneo**: con
JPEG Q85, **6 de 9 cámaras mejoran** (Canon +40,6 pp, Pentax +16,5, Agfa DC-733s +15,6) y **3 empeoran** (las
dos Nikon −2,6 y −3,2; Agfa Sensor530s −0,5). Normalizar a todas por igual no es la respuesta. H3 no es
monótona por **efecto techo**: con β = 0,4 el acierto sin normalizar ya es alto y queda poco margen.

**Exploratorio (con más potencia).** Confirma que normalizar ayuda: Friedman entre las 6 condiciones
χ² = 14,8, p = 0,011; **CORAL vence a "ninguna" incluso tras Holm (p = 0,010)**, la única condición que lo
logra en el test por cámara; el modelo lineal mixto (540 observaciones, cámara como efecto aleatorio) deja a
"ninguna" 5,8 pp por debajo de CORAL (p < 0,001). La correlación entre la brecha inicial de cada cámara y su
ganancia al normalizar es ρ = 0,97 (con la advertencia de acoplamiento matemático, por compartir el término
BACC(ninguna)).

## 5. Prototipo final: normalización según la fuente (Entrega 4)

El hallazgo de la E3 motiva el entregable final: **decidir cámara por cámara** si normalizar, sin reentrenar y
sin etiquetas.

**Señal (sin etiquetas).** Para cada cámara se mide la **distancia** de sus características SPAM a las de la
fuente (Kodak de entrenamiento), en el espacio estandarizado por la fuente, sobre el lote de prueba
**mezclado y sin etiquetas** (el ±1 apenas mueve la distribución). El desplazamiento de media correlaciona con
la brecha real con ρ ≈ 0,85; la distancia de covarianza no aporta y se descarta.

**Umbral (calibrado solo en la fuente).** El control Kodak (otra unidad, misma marca = sin brecha) fija el
nivel de distancia de un cambio de aparato. Una cámara se normaliza (JPEG Q85) solo si su distancia supera ese
nivel por una holgura (×1,8); hay un plateau amplio de umbrales con el mismo resultado.

**Resultado (β = 0,1, BACC media de las 9 cámaras).**

| Política | BACC |
|---|---|
| Nunca normalizar | 84,3 % |
| Siempre CORAL | 90,1 % |
| Siempre JPEG Q85 | 92,7 % |
| **Adaptativa (prototipo)** | **93,3 %** |
| Oráculo (cota superior, usa etiquetas) | 93,4 % |

El prototipo normaliza 5 de 9 cámaras (las de brecha), **acierta la decisión en 8 de 9** y queda a una décima
del oráculo **sin usar etiquetas**. Su valor no es el promedio (apenas +0,6 pp sobre "siempre Q85"), sino que
es **seguro**: deja intactas las Nikon y recupera los +3,2 y +2,6 pp que la normalización uniforme les
quitaría; es casi dominante cámara por cámara (único desacierto menor: Agfa DC-504, −0,7 pp).

## 6. Robustez (Entrega 4)

- **Segundo detector.** Repitiendo la corrida con regresión logística en vez del ensemble FLD, el patrón se
  mantiene: brecha ("ninguna" 82,9 %), ganancia por normalizar (Q85 89,8 %), CORAL 90,1 %, Friedman p = 0,018 y
  CORAL vence a "ninguna" tras Holm (p = 0,010). El fenómeno es del problema, no del clasificador.
- **Dosis-respuesta en Q.** Más compresión ayuda más: Q95 → Q85 → Q75 = 86 → 93 → 93 % (β = 0,1), tendencia
  ordenada de Page L = 117, p = 0,021. Consistente con el mecanismo (más compresión uniforma mejor la huella de
  la cámara).
- **Sensibilidad a n_train.** La brecha ("ninguna" ~83–84 %) y la ganancia por normalizar (+6,4 a +8,5 pp) se
  mantienen al pasar de 250 a 1.000 portadoras de entrenamiento: no es efecto de sub- o sobre-entrenamiento.

## 7. Conclusiones

1. La brecha por CSM es **real, grande y heterogénea** en 9 cámaras no vistas, dominada por falsas alarmas.
2. Normalizar la prueba sin reentrenar **ayuda en promedio**, pero **no parejo**: las hipótesis simples de
   mejora uniforme no se confirman con el test por cámara.
3. Una regla **según la fuente**, calibrada sin etiquetas, resuelve la heterogeneidad: alcanza casi el oráculo y
   es segura. Es la contribución del proyecto y el puente con la etapa 3 de la tesis.
4. El fenómeno es **robusto** (segundo detector, dosis-respuesta, tamaño de entrenamiento).

## 8. Límites y trabajo futuro

- A payload bajo (β = 0,05) **CORAL supera al JPEG** (84 % vs 79 %): un prototipo completo adaptaría el **tipo**
  de normalización (JPEG vs CORAL) según cámara y payload, no solo la decisión de normalizar.
- Inserción ±1 **no adaptativa**; falta el caso en que recomprimir también dañe el mensaje (recompresión del
  stego), pendiente como extensión.
- El umbral usa una **holgura fija**; conviene calibrarlo por validación cruzada en la fuente.
- Dresden es pequeño y en dominio espacial reescalado; las cámaras Agfa tienen pocas imágenes.

## 9. Reproducibilidad

- `notebooks/01_PoC_preliminar.ipynb` (E2, PoC), `02_experimentos_hipotesis.ipynb` (E3, confirmatoria),
  `03_prototipo_final.ipynb` (E4, prototipo + robustez). "Run All" desde una cuenta externa: el notebook clona
  el repo, descarga el subconjunto Dresden (ZIP público, gdown) y **carga los CSV ya generados** para no
  re-correr el cómputo.
- Código: `src/` (features SPAM numba, modelos FLD/logreg/CORAL, transformaciones, experimento, análisis,
  pruebas, prototipo adaptativo). Resultados: `results/` (`metrics_summary.csv`, `metrics_logreg.csv`,
  `distancias_fuente.csv`, `sensibilidad_ntrain.csv`, `tasas_error_por_camara.csv`, `*_pruebas.json`). Figuras:
  `results/figures/`.

## Referencias

- T. Gloe y R. Böhme, "The 'Dresden Image Database' for benchmarking digital image forensics," *Proc. ACM SAC*, 2010.
- T. Pevný, P. Bas y J. Fridrich, "Steganalysis by subtractive pixel adjacency matrix," *IEEE TIFS*, 5(2), 2010.
- J. Fridrich y J. Kodovský, "Rich models for steganalysis of digital images," *IEEE TIFS*, 7(3), 2012.
- J. Kodovský, J. Fridrich y V. Holub, "Ensemble classifiers for steganalysis of digital media," *IEEE TIFS*, 7(2), 2012.
- J. Kodovský, V. Sedighi y J. Fridrich, "Study of cover source mismatch in steganalysis and ways to mitigate its impact," *Proc. SPIE 9028*, 2014.
- B. Sun, J. Feng y K. Saenko, "Return of frustratingly easy domain adaptation," *Proc. AAAI*, 2016.
- Y. Li, N. Wang, J. Shi, J. Liu y X. Hou, "Revisiting batch normalization for practical domain adaptation," *arXiv:1603.04779*, 2016.
