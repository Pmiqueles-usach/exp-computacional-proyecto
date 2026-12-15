# ¿Normalizar la imagen o alinear las características? Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis clásico (Dresden)

[![Prototipo final en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Pmiqueles-usach/exp-computacional-proyecto/blob/main/notebooks/03_prototipo_final.ipynb)

**▶ Ejecutar el prototipo final en Google Colab (Entrega 4 · Run All, sin configurar nada):**
<https://colab.research.google.com/github/Pmiqueles-usach/exp-computacional-proyecto/blob/main/notebooks/03_prototipo_final.ipynb>

**▶ PoC preliminar (Entrega 2):**
<https://colab.research.google.com/github/Pmiqueles-usach/exp-computacional-proyecto/blob/main/notebooks/01_PoC_preliminar.ipynb>

Proyecto del Módulo 3 de Experimentación Computacional (Doctorado en Informática, 2º semestre 2026).

**Pregunta de investigación.** Un detector clásico de estegoanálisis (SPAM 686-D + ensemble FLD) se entrena con
imágenes de una sola cámara (Kodak EasyShare M1063) para detectar esteganografía **LSB ±1 no adaptativa**
(no S-UNIWARD/WOW; β = tasa de cambio = tamaño del mensaje). Al evaluarlo en otros modelos de cámara pierde
precisión (Cover Source Mismatch, CSM). **¿Se recupera esa precisión normalizando la imagen de prueba —sin
reentrenar— al detectar ese stego LSB ±1?** Se comparan dos normalizaciones: la recompresión JPEG a calidad fija
y la alineación de las características con CORAL. La pregunta incluye si el efecto es general entre cámaras y si
depende del payload (tamaño del mensaje).

### Hipótesis preregistradas (H1–H3)
Unidad de análisis: la cámara no vista (n = 9); α = 0,05 con corrección de Holm. Preinscritas en la Entrega 1,
**antes** de ver los datos.

| | Hipótesis (sobre la detección del stego **LSB ±1 no adaptativo**) | Prueba |
|---|---|---|
| **H1** | Con β = 0,1, recomprimir a JPEG Q85 **aumenta** la BACC frente a no normalizar | Wilcoxon pareado |
| **H2** | La ganancia **no depende de la cámara fuente**: tabla Kodak ≈ Q85 (± 2 pp) | TOST (equivalencia) |
| **H3** | La ganancia **crece con el tamaño del mensaje LSB** (0,05 < 0,1 < 0,4) | Tendencia de Page |

## Resultados en una mirada

**La brecha es heterogénea.** Recomprimir (JPEG Q85) ayuda mucho donde hay brecha (Canon +40,6 pp, Pentax +16,5,
Agfa DC-733s +15,6) y estorba donde no la hay (las Nikon pierden 2–3 pp): 6 de 9 cámaras mejoran, 3 empeoran.

![Delta por cámara al recomprimir](results/figures/e3_delta_camaras.png)

**El error es sobre todo falsas alarmas.** Sin normalizar, las cámaras con brecha marcan casi toda foto limpia
como stego (FPR: Canon ~100 %, Agfa-733s 59 %, Pentax 55 %); con Q85 el FPR se desploma. El reverso: en las Nikon
Q85 sube el FNR, por eso no conviene normalizarlas.

![Tasas de error FPR/FNR por cámara](results/figures/e4_tasas_error.png)

**El prototipo según la fuente casi alcanza el oráculo, sin etiquetas.** Decide cámara por cámara si normalizar:
llega a 93,3 % (oráculo 93,4 %) y, sobre todo, es seguro (no daña las cámaras bien emparejadas).

![Políticas de normalización](results/figures/e4_politicas.png)

## Datos
Dresden Image Database (Gloe & Böhme, 2010) vía Kaggle: <https://www.kaggle.com/datasets/micscodes/dresden-image-database>.
Paper original del dataset: <https://doi.org/10.1145/1774088.1774427>.
Se usa un subconjunto de 5,167 portadoras en escala de grises (256×256, LANCZOS) de 10 modelos de cámara,
generado con `scripts/prepare_subset.py` y publicado como ZIP con enlace público (gdown).

| Rol | Cámara | Imágenes |
|---|---|---|
| Entrenamiento (fuente) | Kodak M1063, dispositivos 0–2 | 1,360 (se muestrean 1,000 por semilla) |
| Control (mismo modelo, otro dispositivo) | Kodak M1063, dispositivos 3–4 | 1,031 |
| Prueba (9 modelos no vistos) | Fujifilm J50, Nikon D70, Nikon D70s, Canon Ixus55, Pentax W60, 4 Agfa | 2,776 |

## Estructura
```
notebooks/01_PoC_preliminar.ipynb          Entrega 2 (01-dic): Proof-of-Concept
notebooks/02_experimentos_hipotesis.ipynb  Entrega 3 (08-dic): corrida completa + tests
notebooks/03_prototipo_final.ipynb         Entrega 4 (15-dic): prototipo final
src/data_loader.py      descarga reproducible, índice y partición por cámara/dispositivo
src/transformaciones.py inserción ±1 (numpy broadcasting) y normalizaciones JPEG
src/features.py         SPAM 686-D compilado con numba (nogil)
src/models.py           ensemble FLD, regresión logística, CORAL, métricas
src/experimento.py      grilla completa paralelizada con Dask -> results/metrics_summary.csv
src/stats_tests.py      Wilcoxon, t pareado, TOST, Friedman, Page, Holm, bootstrap, modelo mixto
src/analisis.py         pruebas preregistradas H1–H3
scripts/prepare_subset.py  construye el subconjunto desde Kaggle
docs/                   propuesta (Entrega 1) y reporte final
```

## Ejecución
```bash
pip install -r requirements.txt
python -m src.experimento --quick          # piloto: ~1 min
python -m src.experimento                  # 10 semillas x 3 tasas x 6 condiciones x 10 dominios
python -m src.analisis results/metrics_summary.csv
```
En Colab: abrir `notebooks/01_PoC_preliminar.ipynb` y ejecutar "Run All". La celda 1 clona este repositorio y la celda 2
descarga el subconjunto desde el enlace público.

## Entregas
| Entrega | Fecha | Contenido |
|---|---|---|
| 1 | 17–24 nov | Problema, pregunta, hipótesis, plausibilidad, diseño y plan (`docs/Propuesta_Entrega1.md`) |
| 2 | 01 dic | PoC en Colab público con datos reales (`01_PoC_preliminar.ipynb`) |
| 3 | 08 dic | Corrida completa, tests estadísticos y reporte parcial (`02_...`) |
| 4 | 15 dic | Prototipo final, tests exhaustivos (2º detector, robustez), reporte final (`03_...`) |
