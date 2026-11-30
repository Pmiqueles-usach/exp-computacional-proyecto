"""
Genera la presentación de la Entrega 1 (pptx) y sus figuras a partir del piloto.

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E1.py results/piloto_3semillas.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.analisis import CONTROL, analizar, por_camara  # noqa: E402

# Paleta (categórica validada, en orden fijo) y tokens de texto
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
TXT, TXT2, GRIS, SUPERFICIE = "#0b0b0b", "#52514e", "#d9d8d4", "#fcfcfb"
rgb = lambda h: RGBColor.from_string(h.lstrip("#"))

plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRIS, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": SUPERFICIE, "axes.facecolor": SUPERFICIE})


def figuras(res, dir_fig):
    agg = por_camara(res)
    b = agg[(agg.tasa_cambio == 0.1)]
    base = b[b.condicion == "ninguna"].sort_values("bacc")
    # Fig. 1: brecha CSM (una serie, sin leyenda; el control se distingue por etiqueta y tono)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    colores = [AZUL if d != CONTROL else "#86b6ef" for d in base.dominio]
    ax.barh(base.dominio, base.bacc, color=colores, height=0.6)
    for y, (v, f) in enumerate(zip(base.bacc, base.fpr)):
        ax.text(v + 0.005, y, f"{v:.2f}  (FPR {f:.2f})", va="center", fontsize=8, color=TXT2)
    ax.axvline(0.5, color=GRIS, lw=1, ls="--")
    ax.set_xlim(0.45, 1.12); ax.set_xlabel("BACC sin normalizar (β = 0.1)")
    ax.set_title("Pérdida por CSM (entrenamiento: Kodak)", fontsize=10, color=TXT, loc="left")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e1_brecha_csm.png", dpi=200); plt.close(fig)

    # Fig. 2: Δ BACC vs 'ninguna' por cámara no vista (3 series, leyenda + etiquetas en el título)
    ext = b[b.dominio != CONTROL].pivot(index="dominio", columns="condicion", values="bacc")
    orden = (ext["jpeg_q85"] - ext["ninguna"]).sort_values().index
    fig, ax = plt.subplots(figsize=(6.2, 4.3))
    for k, (c, col, et) in enumerate([("jpeg_q85", AZUL, "JPEG Q85"), ("jpeg_tabla_kodak", NARANJA, "JPEG tabla Kodak"),
                                       ("coral", AQUA, "CORAL")]):
        d = (ext[c] - ext["ninguna"]).loc[orden] * 100
        ax.scatter(d.values, [i + (k - 1) * 0.22 for i in range(len(d))], s=36, color=col, label=et,
                   edgecolor=SUPERFICIE, linewidth=1.5, zorder=3)
    ax.axvline(0, color=TXT2, lw=1)
    ax.set_yticks(range(len(orden)), orden); ax.set_xlabel("Δ BACC frente a no normalizar (pp), β = 0.1")
    ax.set_title("Efecto de la normalización por cámara no vista", fontsize=10, color=TXT, loc="left")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3)
    ax.xaxis.set_label_coords(0.5, -0.07)
    fig.tight_layout(); fig.savefig(dir_fig / "e1_delta_normalizacion.png", dpi=200); plt.close(fig)

    tabla = agg[agg.dominio != CONTROL].groupby(["tasa_cambio", "condicion"]).bacc.mean().unstack()
    return tabla


# ---------------------------------------------------------------- utilidades pptx
def nueva(prs, titulo, seccion=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    barra = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08))
    barra.fill.solid(); barra.fill.fore_color.rgb = rgb(AZUL); barra.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(12.3), Inches(0.8)).text_frame
    tb.text = titulo; p = tb.paragraphs[0]; p.font.size = Pt(28); p.font.bold = True; p.font.color.rgb = rgb(TXT)
    if seccion:
        t2 = s.shapes.add_textbox(Inches(0.5), Inches(7.0), Inches(12.3), Inches(0.4)).text_frame
        t2.text = seccion; t2.paragraphs[0].font.size = Pt(10); t2.paragraphs[0].font.color.rgb = rgb(TXT2)
    return s


def vinetas(s, items, x=0.5, y=1.25, w=12.3, h=5.6, tam=18):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        nivel = 1 if it.startswith("  ") else 0
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ("– " if nivel else "• ") + it.strip()
        p.level = nivel; p.font.size = Pt(tam - 3 * nivel); p.space_after = Pt(6)
        p.font.color.rgb = rgb(TXT if nivel == 0 else TXT2)
    return tf


def tabla_pptx(s, filas, x, y, w, anchos=None, tam=12):
    t = s.shapes.add_table(len(filas), len(filas[0]), Inches(x), Inches(y), Inches(w),
                           Inches(0.4 * len(filas))).table
    for i, fila in enumerate(filas):
        for j, v in enumerate(fila):
            c = t.cell(i, j); c.text = str(v)
            for p in c.text_frame.paragraphs:
                p.font.size = Pt(tam); p.font.bold = (i == 0)
                p.font.color.rgb = rgb("#ffffff" if i == 0 else TXT)
            c.fill.solid(); c.fill.fore_color.rgb = rgb(AZUL if i == 0 else ("#f0efec" if i % 2 else "#ffffff"))
    if anchos:
        for j, a in enumerate(anchos):
            t.columns[j].width = Emu(int(Inches(a)))
    return t


def caja(s, x, y, w, h, texto, color):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid(); r.fill.fore_color.rgb = rgb(color); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.text = texto
    for p in tf.paragraphs:
        p.font.size = Pt(13); p.font.color.rgb = rgb("#ffffff"); p.font.bold = True
    return r


def main():
    csv = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "results" / "piloto_3semillas.csv")
    res = pd.read_csv(csv)
    dir_fig = RAIZ / "results" / "figures"; dir_fig.mkdir(parents=True, exist_ok=True)
    tabla = figuras(res, dir_fig)
    out = analizar(res)
    n_sem = res.seed.nunique()

    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    pie = "Experimentación Computacional · Módulo 3 · Entrega 1"

    # 1. Portada
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    fondo.fill.solid(); fondo.fill.fore_color.rgb = rgb("#184f95"); fondo.line.fill.background()
    tf = s.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.7), Inches(3)).text_frame; tf.word_wrap = True
    tf.text = "¿Normalizar la imagen o alinear las características?"
    tf.paragraphs[0].font.size = Pt(36); tf.paragraphs[0].font.bold = True; tf.paragraphs[0].font.color.rgb = rgb("#ffffff")
    for txt, tam in [("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis clásico (Dresden, Kaggle)", 22),
                     ("", 12), ("Experimentación Computacional · Módulo 3 · Entrega 1: proyecto, hipótesis y planificación", 16),
                     ("Doctorado en Informática · Noviembre 2026", 16)]:
        p = tf.add_paragraph(); p.text = txt; p.font.size = Pt(tam); p.font.color.rgb = rgb("#cde2fb")
    franja = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.6), Inches(11.7), Inches(1.1))
    franja.fill.solid(); franja.fill.fore_color.rgb = rgb("#ffffff"); franja.line.fill.background()
    tl = franja.text_frame; tl.word_wrap = True
    for i, (et, url) in enumerate([("Dataset (Kaggle): ", "https://www.kaggle.com/datasets/micscodes/dresden-image-database"), ("Paper original del dataset: ", "https://doi.org/10.1145/1774088.1774427")]):
        p = tl.paragraphs[0] if i == 0 else tl.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        r0 = p.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb(TXT)
        r = p.add_run(); r.text = url; r.hyperlink.address = url; r.font.color.rgb = rgb(AZUL)
        for x in (r0, r):
            x.font.size = Pt(15)

    # 2. Problema
    s = nueva(prs, "Problema: Cover Source Mismatch (CSM)", pie)
    vinetas(s, ["Estegoanálisis: decidir si una imagen oculta un mensaje (p. ej., exfiltración de datos en una red)",
                "Los detectores se entrenan con pocas fuentes, pero en despliegue las imágenes vienen de muchas cámaras",
                "CSM: la diferencia entre la fuente de entrenamiento y la de prueba degrada la detección (Kodovský et al., 2014; Giboulot et al., 2018)",
                "  El error típico son las falsas alarmas: portadoras limpias declaradas stego",
                "Reentrenar con cada fuente no es viable, así que se buscan correcciones en el momento de la prueba, sin reentrenar",
                "Vínculo con la tesis: con SRNet (Kodak → Fujifilm), la recompresión JPEG de la prueba mejoró +9 a +15 pp a 0.4 bpp",
                "  Pero eso es 1 par de cámaras y 1 familia de detector: ¿el efecto es general?"])

    # 3. Proyecto base y soluciones
    s = nueva(prs, "Proyecto base (Kaggle) y soluciones existentes", pie)
    vinetas(s, ["Datos: Dresden Image Database (Gloe & Böhme, 2010)",
                "  Subconjunto: 5,167 portadoras, 10 modelos de cámara, escala de grises 256×256, varios dispositivos por modelo",
                "Solución conocida (\"resuelta\" en una sola fuente): características SPAM 686-D (Pevný et al., 2010) + ensemble FLD (Kodovský et al., 2012)",
                "Mitigaciones del CSM propuestas en la literatura:",
                "  Entrenar con más fuentes, o con clasificadores más simples (Lubenko & Ker, 2012)",
                "  Adaptación de dominio sin etiquetas: AdaBN (Li et al., 2016) y CORAL (Sun et al., 2016)",
                "  Normalizar la imagen (recompresión): no se ha evaluado de forma sistemática entre cámaras"], tam=17)
    tf = s.shapes.add_textbox(Inches(0.5), Inches(5.9), Inches(12.3), Inches(0.9)).text_frame
    for i, (et, url) in enumerate([("Dataset (Kaggle): ", "https://www.kaggle.com/datasets/micscodes/dresden-image-database"), ("Paper original del dataset: ", "https://doi.org/10.1145/1774088.1774427")]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r0 = p.add_run(); r0.text = et; r0.font.bold = True
        r = p.add_run(); r.text = url; r.hyperlink.address = url; r.font.color.rgb = rgb(AZUL)
        for x in (r0, r):
            x.font.size = Pt(15)

    # 4. Pregunta
    s = nueva(prs, "Objetivo y pregunta de investigación", pie)
    caja(s, 0.6, 1.4, 12.1, 1.9, "PI. Un detector SPAM + FLD se entrena sólo con Kodak M1063. ¿Normalizar la portadora de una cámara no vista "
         "con recompresión JPEG reduce la pérdida por CSM sin reentrenar? ¿Se debe a la similitud con la fuente o es un efecto genérico de "
         "la compresión? ¿Cambia con el payload?", "#184f95")
    vinetas(s, ["Objetivo: medir, en un diseño leave-camera-out (9 cámaras no vistas), dos familias de normalización sin reentrenamiento",
                "  A nivel imagen: JPEG Q95 / Q85 / Q75 y JPEG con la tabla de cuantización de Kodak",
                "  A nivel características: CORAL (alineación de covarianza con imágenes de prueba sin etiqueta), el análogo clásico de AdaBN",
                "No se pregunta si el CSM degrada la detección (eso ya se sabe): se usa sólo como verificación de manipulación"],
            y=3.6, h=3.2, tam=17)

    # 5. Plausibilidad
    s = nueva(prs, "Argumentos de plausibilidad", pie)
    vinetas(s, ["Mecanismo: la inserción ±1 agrega ruido independiente y SPAM modela la dependencia entre píxeles vecinos",
                "  Cada cámara deja su huella (ruido de sensor, procesamiento, tabla JPEG), que el detector confunde con stego",
                "  Recomprimir con una tabla común reemplaza esa huella; el mensaje se inserta después y no se atenúa",
                "Evidencia propia (tesis, SRNet): +9 a +15 pp a 0.4 bpp, sin especificidad de tabla, y sin efecto a 0.1 bpp",
                "  Esto motiva H2 (no especificidad) y H3 (dependencia del payload)",
                "Literatura: la alineación de momentos (CORAL/AdaBN) reduce el desplazamiento de dominio sin etiquetas",
                f"Piloto con datos reales ({n_sem} semillas): brecha CSM heterogénea y dominada por FPR; las normalizaciones cambian la BACC en varios pp"])

    # 6. Hipótesis
    s = nueva(prs, "Hipótesis preregistradas (falsables)", pie)
    tabla_pptx(s, [["", "Hipótesis alternativa", "Se rechaza H0 si…", "Prueba"],
                   ["H1", "β = 0.1: JPEG Q85 aumenta la BACC frente a no normalizar", "mediana Δ > 0, p < α", "Wilcoxon exacto unilateral, r biserial, IC bootstrap"],
                   ["H2", "La ganancia no es específica de la fuente: tabla Kodak ≈ Q85 (± 2 pp)", "|Δ| < 2 pp", "TOST pareado (equivalencia)"],
                   ["H3", "La ganancia de Q85 crece con el payload (β 0.05 < 0.1 < 0.4)", "tendencia ordenada", "Prueba de tendencia de Page"]],
               0.5, 1.4, 12.3, anchos=[0.7, 5.2, 2.6, 3.8], tam=13)
    vinetas(s, ["Unidad de análisis: la cámara no vista (n = 9), con la BACC promediada sobre 10 semillas; α = 0.05 con corrección de Holm sobre H1–H3",
                "Exploratorio: Friedman entre las 6 condiciones, dosis-respuesta en Q, CORAL frente a JPEG, modelo mixto BACC ~ condición + (1 | cámara), 2º detector"],
            y=4.4, h=2.4, tam=15)

    # 7. Diseño experimental
    s = nueva(prs, "Diseño experimental", pie)
    tabla_pptx(s, [["Tipo", "Variable", "Niveles"],
                   ["Independiente", "Normalización de la prueba", "ninguna · JPEG Q95 · Q85 · Q75 · tabla Kodak · CORAL"],
                   ["Independiente", "Tasa de cambio ±1 (β)", "0.4 (≈ 0.8 bpp) · 0.1 · 0.05"],
                   ["Bloque", "Dominio de prueba", "9 modelos no vistos + control Kodak (dispositivos 3–4)"],
                   ["Réplica", "Semilla", "10 (muestra de entrenamiento, clave de inserción, subespacios FLD)"],
                   ["Dependiente", "BACC (principal); FPR, FNR, AUC", "umbral fijado en el entrenamiento"],
                   ["Controlada", "Detector y datos", "SPAM 686-D + FLD (L = 51, d = 200); 1,000 + 1,000 de entrenamiento; 256×256 gris"]],
               0.5, 1.4, 12.3, anchos=[1.8, 3.6, 6.9], tam=13)
    vinetas(s, ["10 semillas × 3 β × 6 condiciones × 10 dominios = 1,800 evaluaciones → results/metrics_summary.csv"], y=5.2, h=1, tam=15)

    # 8. Protocolo
    s = nueva(prs, "Protocolo: entrenar una vez, normalizar sólo la prueba", pie)
    pasos = [("Kodak dispositivos 0–2\n1,000 portadoras + stego ±1", AZUL), ("SPAM 686-D (numba)\n→ ensemble FLD", AZUL),
             ("Cámara no vista:\nnormalizar la PORTADORA", NARANJA), ("Insertar ±1 después\n(el stego no se convierte)", NARANJA),
             ("SPAM → (CORAL) → FLD\numbral de entrenamiento", AQUA), ("BACC / FPR por cámara\n→ pruebas H1–H3", AQUA)]
    for i, (t, c) in enumerate(pasos):
        caja(s, 0.5 + i * 2.1, 2.0, 1.9, 1.6, t, c)
    vinetas(s, ["Las etiquetas de la prueba no se usan nunca: ni para el umbral ni para CORAL (que usa las imágenes de prueba sin etiqueta)",
                "La condición \"ninguna\" usa la misma inserción, así que Δ aísla el efecto de la normalización",
                "Control Kodak 3–4: separa el cambio de dispositivo del cambio de modelo de cámara (consejo del tutor de tesis: \"Kodak vs. Kodak\")"],
            y=4.2, h=2.6, tam=16)

    # 9. Piloto: brecha
    s = nueva(prs, f"Piloto con datos reales ({n_sem} semillas): la brecha CSM existe y es heterogénea", pie)
    s.shapes.add_picture(str(dir_fig / "e1_brecha_csm.png"), Inches(0.4), Inches(1.2), height=Inches(5.6))
    bc = out["brecha_csm"]
    vinetas(s, [f"β = 0.1: control Kodak {bc[0.1]['control']:.3f} frente a {bc[0.1]['no_vistas_media']:.3f} de media en las no vistas (mínimo {bc[0.1]['no_vistas_min']:.3f})",
                "La pérdida se concentra en unas pocas cámaras y casi toda es FPR (falsas alarmas)",
                "Igual que con SRNet en la tesis, ahora con un detector clásico",
                "Por eso la unidad de análisis es la cámara, no la imagen"], x=9.2, y=1.4, w=3.9, h=5.4, tam=14)

    # 10. Piloto: normalización
    s = nueva(prs, "Piloto: efecto de las normalizaciones (preliminar, no confirmatorio)", pie)
    s.shapes.add_picture(str(dir_fig / "e1_delta_normalizacion.png"), Inches(0.4), Inches(1.2), height=Inches(5.6))
    conds = ["ninguna", "jpeg_q95", "jpeg_q85", "jpeg_q75", "jpeg_tabla_kodak", "coral"]
    nombres = ["ninguna", "Q95", "Q85", "Q75", "Kodak", "CORAL"]
    filas = [["β"] + nombres] + [[f"{b:g}"] + [f"{tabla.loc[b, c]:.3f}" for c in conds] for b in sorted(tabla.index, reverse=True)]
    tabla_pptx(s, filas, 9.0, 1.4, 4.1, tam=10)
    vinetas(s, ["BACC media de las 9 no vistas", f"H1 (piloto): Δ mediana = {out['H1']['mediana_delta']*100:+.1f} pp, p = {out['H1']['p']:.3f}",
                "Compromiso: ayuda donde hay brecha (Canon, Agfa DC-733s, Pentax) y cuesta algo donde no la hay (Nikon)",
                "Tabla Kodak empeora Fujifilm: H2 no es trivial",
                "Confirmatorio: semillas nuevas 100–109"], x=9.0, y=3.3, w=4.1, h=3.6, tam=12)

    # 11. Operacionalización
    s = nueva(prs, "Estrategia de operacionalización", pie)
    vinetas(s, ["GitHub + Colab con la estructura del curso: notebooks/ (01 PoC, 02 hipótesis, 03 final), src/, results/",
                "  \"Run All\" desde una cuenta externa: clona el repositorio y descarga el subconjunto (ZIP público, gdown)",
                "Código eficiente:",
                "  SPAM compilado con numba (nogil): ~1 ms por imagen",
                "  Inserción ±1 con broadcasting de numpy; ensemble FLD y bootstrap vectorizados",
                "  Dask (bag + distributed.Client) para extraer en paralelo normalización → inserción → SPAM",
                "src/stats_tests.py: Wilcoxon, t pareado, TOST, Friedman, Page, Holm, bootstrap, modelo mixto (statsmodels)",
                "src/analisis.py aplica exactamente las pruebas preregistradas (evita análisis a posteriori)"], tam=17)

    # 12. Amenazas
    s = nueva(prs, "Amenazas a la validez", pie)
    vinetas(s, ["Interna: sin fuga de etiquetas de prueba; Δ pareado con la misma inserción; control de dispositivo",
                "Estadística: n = 9 cámaras (p mínimo exacto 1/512), tamaños de efecto e IC, Holm; modelo mixto con las 10 semillas",
                "Externa: ±1 no adaptativo (S-UNIWARD queda como extensión), Dresden pequeño y reescalado, cámaras Agfa con pocas imágenes",
                "De constructo: además de la BACC se informa la FPR, porque con baja prevalencia de stego las falsas alarmas son el costo real"], tam=18)

    # 13. Plan
    s = nueva(prs, "Plan de trabajo", pie)
    tabla_pptx(s, [["Semana", "Entrega", "Actividades"],
                   ["17–24 nov", "E1 Proyecto", "Propuesta, hipótesis preregistradas, piloto funcionando; confirmación del tema por correo"],
                   ["25 nov – 01 dic", "E2 PoC", "Repositorio GitHub + ZIP público; 01_PoC_preliminar en Colab (Run All externo); tiempos"],
                   ["02 – 08 dic", "E3 Avance", "Corrida completa con 10 semillas; H1–H3 + Holm, Friedman, modelo mixto; reporte parcial"],
                   ["09 – 15 dic", "E4 Final", "Robustez (regresión logística, n_train, Q), dosis-respuesta, figuras, reporte final + 03_prototipo"]],
               0.5, 1.5, 12.3, anchos=[2.0, 2.0, 8.3], tam=14)

    # 14. Referencias
    s = nueva(prs, "Referencias", pie)
    vinetas(s, ["Gloe & Böhme (2010). The 'Dresden Image Database' for benchmarking digital image forensics. ACM SAC.",
                "Pevný, Bas & Fridrich (2010). Steganalysis by subtractive pixel adjacency matrix. IEEE TIFS 5(2).",
                "Kodovský, Fridrich & Holub (2012). Ensemble classifiers for steganalysis of digital media. IEEE TIFS 7(2).",
                "Fridrich & Kodovský (2012). Rich models for steganalysis of digital images. IEEE TIFS 7(3).",
                "Lubenko & Ker (2012). Steganalysis with mismatched covers: Do simple classifiers help? ACM MM&Sec.",
                "Kodovský, Sedighi & Fridrich (2014). Study of cover source mismatch in steganalysis and ways to mitigate its impact. Proc. SPIE 9028.",
                "Sun, Feng & Saenko (2016). Return of frustratingly easy domain adaptation. AAAI.",
                "Li et al. (2016). Revisiting batch normalization for practical domain adaptation. arXiv:1603.04779.",
                "Giboulot, Cogranne & Bas (2018). Steganalysis into the wild: How to define a source? Electronic Imaging.",
                "Boroumand, Chen & Fridrich (2019). Deep residual network for steganalysis of digital images. IEEE TIFS 14(5)."], tam=13)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega1_Modulo3.pptx"
    destino.parent.mkdir(parents=True, exist_ok=True)
    prs.save(destino)
    print("Presentación:", destino)


if __name__ == "__main__":
    main()
