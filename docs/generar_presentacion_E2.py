"""
Presentación de la Entrega 2 (Prueba de Concepto) con la PLANTILLA INSTITUCIONAL USACH (16:9, variante A).

El entregable que se presenta es el notebook `notebooks/01_PoC_preliminar.ipynb`, ejecutado con "Run All";
este deck es el apoyo visual: una lámina por sección del notebook, con el guion en las notas del orador
(ver docs/presentaciones/Guion_Presentacion_E2.md). Reutiliza los ayudantes del generador de la Entrega 1.

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E2.py results/poc_metrics.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))

# Reutiliza toda la maquinaria de la plantilla institucional (ayudantes, colores, apertura de plantilla).
import generar_presentacion_E1_usach as u  # noqa: E402
from generar_presentacion_E1_usach import (  # noqa: E402
    AZUL, AZUL_OSCURO, AQUA, NARANJA, FONDO_FRASE,
    GRIS, SUPERFICIE, TXT, TXT2, rgb,
    abrir_plantilla, nueva, caja_texto, tarjeta, frase, vinetas, tabla_pptx,
    texto, notas, filas_investigacion, flecha, mover_lamina)
from src.analisis import CONTROL, por_camara, analizar  # noqa: E402
from src.data_loader import leer_gris  # noqa: E402
from src.transformaciones import insertar_pm1  # noqa: E402

PIE = "Experimentación Computacional · Módulo 3 · Entrega 2 · PoC"
REPO = "https://github.com/Pmiqueles-usach/exp-computacional-proyecto"
DATASET = "https://www.kaggle.com/datasets/micscodes/dresden-image-database"
BETA = 0.1
# Orden de condiciones para las tablas (de "no hacer nada" a las traducciones)
COND_ORDEN = ["ninguna", "jpeg_q95", "jpeg_q85", "jpeg_q75", "jpeg_tabla_kodak", "coral"]
COND_NOMBRE = {"ninguna": "Sin hacer nada", "jpeg_q95": "JPEG Q95", "jpeg_q85": "JPEG Q85",
               "jpeg_q75": "JPEG Q75", "jpeg_tabla_kodak": "JPEG tabla Kodak", "coral": "CORAL"}


# ---------------------------------------------------------------- figuras (datos reales del PoC)
def fig_brecha(agg, dir_fig):
    """BACC por cámara sin normalizar (β = 0.1), con la línea del azar; resalta el control y las cámaras caídas."""
    b = agg[(agg.tasa_cambio == BETA) & (agg.condicion == "ninguna")].sort_values("bacc")
    etiq = [("Kodak (otra unidad, mismo modelo)" if d == CONTROL else d) for d in b.dominio]
    colores = [AQUA if d == CONTROL else (NARANJA if v < 0.8 else AZUL) for d, v in zip(b.dominio, b.bacc)]
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    ax.barh(etiq, b.bacc * 100, color=colores, height=0.62)
    for y, v in enumerate(b.bacc * 100):
        ax.text(v + 0.8, y, f"{v:.0f} %", va="center", fontsize=10, color=TXT)
    ax.axvline(50, color=TXT2, lw=1.2, ls="--")
    ax.text(50.8, 0.1, "50 % = azar", fontsize=9, color=TXT2)
    ax.set_xlim(40, 108); ax.set_xlabel("% de acierto (BACC) del detector entrenado sólo con Kodak, β = 0.1")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e2_brecha.png", dpi=200); plt.close(fig)


def fig_antes_despues(agg, dir_fig):
    """Antes (sin normalizar) y después (JPEG Q85) por cámara no vista, β = 0.1."""
    b = agg[(agg.tasa_cambio == BETA) & (agg.dominio != CONTROL)]
    p = b.pivot(index="dominio", columns="condicion", values="bacc").sort_values("ninguna") * 100
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    y = np.arange(len(p))
    for i, (a, d) in enumerate(zip(p["ninguna"], p["jpeg_q85"])):
        ax.plot([a, d], [i, i], color=GRIS, lw=2.5, zorder=1)
    ax.scatter(p["ninguna"], y, s=62, color=NARANJA, label="Sin hacer nada", zorder=3, edgecolor=SUPERFICIE)
    ax.scatter(p["jpeg_q85"], y, s=62, color=AZUL, label="Después de \"fotocopiar\" (JPEG Q85)", zorder=3,
               edgecolor=SUPERFICIE)
    ax.set_yticks(y, p.index); ax.axvline(50, color=TXT2, lw=1, ls="--")
    ax.set_xlim(45, 103); ax.set_xlabel("% de acierto (BACC), β = 0.1")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.tight_layout(); fig.savefig(dir_fig / "e2_antes_despues.png", dpi=200); plt.close(fig)


def fig_textura_spam(dir_fig):
    """Ejemplo visual de la 'textura fina' que lee SPAM: foto → residual entre píxeles vecinos →
    acercamiento, y cómo el mensaje ±1 se suma a ese ruido fino (lo que SPAM detecta)."""
    ruta = sorted((RAIZ / "data" / "raw" / "Cover").glob("*Kodak_M1063_0_*.png"))[5]
    img = leer_gris(ruta).astype(int)
    resid = img[:, 1:] - img[:, :-1]                      # diferencia horizontal entre vecinos (residual SPAM)
    y0, x0, sz = 150, 60, 48                              # recorte para el acercamiento
    crop = resid[y0:y0 + sz, x0:x0 + sz]
    stego = insertar_pm1(img.astype(np.uint8), 0.4, np.random.default_rng(0)).astype(int)
    crop_st = (stego[:, 1:] - stego[:, :-1])[y0:y0 + sz, x0:x0 + sz]
    fig, axs = plt.subplots(1, 4, figsize=(13.0, 3.6))
    lim = 12
    axs[0].imshow(img, cmap="gray", vmin=0, vmax=255)
    axs[0].set_title("1 · Foto original\n(lo que ve el ojo)", fontsize=11, color=TXT, pad=6)
    axs[1].imshow(resid, cmap="RdBu", vmin=-lim, vmax=lim)
    axs[1].add_patch(Rectangle((x0, y0), sz, sz, fill=False, ec=NARANJA, lw=1.6))
    axs[1].set_title("2 · Textura fina = diferencia entre\npíxeles vecinos (lo que mira SPAM)", fontsize=11, color=TXT, pad=6)
    axs[2].imshow(crop, cmap="RdBu", vmin=-lim, vmax=lim, interpolation="nearest")
    axs[2].set_title("3 · Acercamiento (foto limpia):\nel ruido fino natural", fontsize=11, color=TXT, pad=6)
    axs[3].imshow(crop_st, cmap="RdBu", vmin=-lim, vmax=lim, interpolation="nearest")
    axs[3].set_title("4 · El mismo trozo con mensaje:\nel ±1 se suma al ruido → SPAM lo nota", fontsize=11, color=TXT, pad=6)
    for a in axs:
        a.axis("off")
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(dir_fig / "e2_textura_spam.png", dpi=200); plt.close(fig)


def salida_consola(s, x, y, w, h, lineas, tam=10):
    """Caja estilo 'consola' (fondo oscuro, letra monoespaciada) con la salida textual VERBATIM del notebook."""
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.04
    r.fill.solid(); r.fill.fore_color.rgb = rgb("#13302d"); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.14); tf.margin_top = tf.margin_bottom = Inches(0.1)
    for i, ln in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = PP_ALIGN.LEFT
        p.font.size = Pt(tam); p.font.name = "DejaVu Sans Mono"
        p.font.color.rgb = rgb("#9fe7c9" if ln.strip().startswith(("camara", "brecha", "H1", "H2", "H3", "holm")) else "#e4f7ef")
        p.space_after = Pt(1)
    return r


# ---------------------------------------------------------------- presentación
def main():
    csv = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "results" / "poc_metrics.csv")
    res = pd.read_csv(csv)
    dir_fig = RAIZ / "results" / "figures"; dir_fig.mkdir(parents=True, exist_ok=True)
    agg = por_camara(res)
    out = analizar(res)
    fig_brecha(agg, dir_fig); fig_antes_despues(agg, dir_fig); fig_textura_spam(dir_fig)

    br = out["brecha_csm"][BETA]
    h1, h2, h3, holm = out["H1"], out["H2"], out["H3"], out["holm"]
    # BACC media por condición (cámaras no vistas, β = 0.1)
    ext = agg[(agg.tasa_cambio == BETA) & (agg.dominio != CONTROL)]
    bacc_cond = ext.groupby("condicion").bacc.mean() * 100
    # FPR sin normalizar por cámara (β = 0.1): las que más fallan
    fpr = agg[(agg.tasa_cambio == BETA) & (agg.condicion == "ninguna")].set_index("dominio").fpr

    prs, portada, triangulo = abrir_plantilla()

    # ---- Portada (lámina institucional: fondo turquesa con el escudo) -------------------------------
    texto(portada, 0.8, 3.7, 11.7, 1.6,
          [("Entrega 2 · Prueba de Concepto", 20, True, "#ffe2bf"),
           ("El pipeline completo corriendo con datos reales:", 26, True, "#ffffff"),
           ("la brecha por cámara existe y la normalización la mueve, sin reentrenar", 22, True, "#ffffff")],
          align=PP_ALIGN.CENTER)
    texto(portada, 0.8, 5.5, 11.7, 0.8,
          [("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis (Dresden)", 15, False, "#e2f3f1"),
           ("Experimentación Computacional · Módulo 3 · Diciembre 2026", 13, False, "#e2f3f1")],
          align=PP_ALIGN.CENTER)
    tl = portada.shapes.add_textbox(Inches(1.6), Inches(6.25), Inches(10.1), Inches(0.6)).text_frame
    tl.word_wrap = True
    for i, (et, url) in enumerate([("Código (Colab + GitHub): ", REPO), ("Datos: ", DATASET)]):
        p = tl.paragraphs[0] if i == 0 else tl.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r0 = p.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb("#ffffff")
        r = p.add_run(); r.text = url; r.font.color.rgb = rgb("#ffffff")
        for x in (r0, r):
            x.font.size = Pt(11)
    notas(portada,
          "Esta semana traigo la prueba de concepto: el mismo diseño de la Entrega 1, pero corriendo con datos "
          "reales de principio a fin. La pregunta sigue siendo la misma: un detector entrenado con una sola cámara "
          "Kodak, evaluado en 9 cámaras que nunca vio, ¿recupera acierto si normalizo la imagen de prueba "
          "—recomprimiéndola en JPEG o alineando sus características con CORAL— sin reentrenar? El PoC no busca "
          "demostrar la hipótesis todavía; muestra cuatro cosas: que el pipeline corre completo, que la brecha CSM "
          "existe y es medible, que las normalizaciones cambian el desempeño, y cuánto cuesta la corrida completa. "
          "Todo se ejecuta con 'Run All' desde una cuenta externa; lo verifiqué clonando el repo en limpio y "
          "descargando el dataset.")

    # ---- Contexto: en qué etapa estamos y qué esperamos ---------------------------------------------
    s = nueva(prs, "¿En qué etapa estamos y qué esperamos hoy?", PIE)
    etapas = [("Entrega 1 ✓", "Problema, pregunta,\nhipótesis y plan", "#8fb0ad"),
              ("Entrega 2 · HOY", "Prueba de Concepto:\nque TODO corre\ncon datos reales", NARANJA),
              ("Entrega 3", "Corrida completa\ncon potencia\n(probar hipótesis)", AQUA),
              ("Entrega 4", "Prototipo final\n+ robustez\n+ reporte", "#8fb0ad")]
    for i, (t, txt, c) in enumerate(etapas):
        caja_texto(s, 0.5 + i * 3.12, 1.3, 2.92, 1.95, t, txt, c, tam=13)
    tarjeta(s, 0.5, 3.55, 6.1, 2.55, "¿Qué es una \"Prueba de Concepto\" (PoC)?",
            "Un programa pequeño que demuestra que la idea es REALIZABLE con datos reales, antes de la corrida "
            "grande. No busca la conclusión final: muestra que el camino funciona y dónde están los problemas.",
            fondo="#f0efec", tam=14)
    tarjeta(s, 6.7, 3.55, 6.1, 2.55, "¿Qué esperamos ver hoy?",
            "1 · Que el pipeline corre de principio a fin.\n2 · Que la brecha entre cámaras EXISTE y se mide.\n"
            "3 · Que \"traducir\" la foto cambia el resultado.\n4 · Cuánto costaría la corrida completa.\n"
            "Lo que NO esperamos aún: una conclusión estadística (eso es la Entrega 3).",
            fondo=FONDO_FRASE, tam=13)
    frase(s, "Hoy mostramos que el proyecto es ejecutable y medible; las conclusiones con potencia vienen después.")
    notas(s, "Primero, para ubicarnos. El proyecto tiene cuatro entregas: en la 1 presenté el problema, la "
             "pregunta y las hipótesis; hoy es la 2, la prueba de concepto; la 3 es la corrida completa con "
             "potencia estadística; y la 4, el prototipo final. ¿Qué es una prueba de concepto? Un programa "
             "pequeño que demuestra que la idea es realizable con datos reales, antes de la corrida grande. No "
             "busca la conclusión final. ¿Qué esperamos ver hoy? Cuatro cosas: que todo corre, que la brecha "
             "entre cámaras existe, que traducir la foto cambia el resultado, y cuánto costaría la corrida "
             "completa. Lo que todavía NO esperamos es una conclusión estadística: eso llega en la Entrega 3.")

    # ---- Glosario en simple -------------------------------------------------------------------------
    s = nueva(prs, "En simple: los términos que voy a usar", PIE)
    tabla_pptx(s, [["Término", "Qué significa, en simple"],
                   ["BACC (acierto balanceado)",
                    "% de aciertos, promediando fotos limpias y fotos con mensaje. Se escribe de 0 a 1: "
                    "0,50 = azar (una moneda), 1,00 = perfecto. Así, 0,98 quiere decir 98 % de acierto."],
                   ["Tasa de cambio (β, \"payload\")",
                    "El tamaño del mensaje: qué proporción de píxeles lo llevan. β = 0,1 → se cambia el 10 % de "
                    "los píxeles en ±1. Más alto = mensaje más grande (y más fácil de detectar)."],
                   ["SPAM 686-D",
                    "El \"lector de textura\" del detector: resume cada foto en 686 números (686-D = 686 "
                    "dimensiones) que describen el ruido fino, que es donde se esconde el mensaje."],
                   ["Detector FLD",
                    "Con esos 686 números decide: ¿foto limpia o con mensaje? Clasificador clásico, sin redes neuronales."],
                   ["CSM (Cover Source Mismatch)",
                    "El problema: el detector se entrenó con una cámara (Kodak) y se prueba con otras; confunde "
                    "la huella de la cámara nueva con un mensaje."],
                   ["FPR (falsa alarma)",
                    "Proporción de fotos LIMPIAS que el detector acusa de tener mensaje. FPR = 1,00 → las acusa a todas."],
                   ["Normalizar (JPEG / CORAL)",
                    "\"Traducir\" la foto (recomprimir en JPEG) o sus medidas (CORAL) antes de revisarla, para "
                    "borrar la huella de la cámara — sin reentrenar el detector."]],
               0.5, 1.2, 12.3, anchos=[3.5, 8.8], tam=13)
    notas(s, "Antes de los resultados, un glosario en simple con los términos que voy a repetir. BACC, acierto "
             "balanceado: el porcentaje de aciertos promediando fotos limpias y con mensaje; lo escribo de 0 a 1, "
             "donde 0,50 es azar y 1,00 es perfecto, así que 0,98 es 98 % de acierto. La tasa de cambio, beta o "
             "payload, es el tamaño del mensaje: qué proporción de píxeles lo llevan. SPAM 686-D es el lector de "
             "textura: resume cada foto en 686 números. FLD es el clasificador que decide con esos números. CSM es "
             "el problema de cambiar de cámara. FPR es la falsa alarma: fotos limpias acusadas. Y normalizar es "
             "traducir la foto o sus medidas antes de revisarla. Con esto, los números de las próximas láminas se "
             "entienden solos.")

    # ---- Ejemplo visual: la "textura fina" que lee SPAM ---------------------------------------------
    s = nueva(prs, "¿Qué es la \"textura fina\"? El ejemplo visual de SPAM 686-D", PIE)
    s.shapes.add_picture(str(dir_fig / "e2_textura_spam.png"), Inches(0.5), Inches(1.35), width=Inches(12.3))
    tarjeta(s, 0.5, 4.95, 12.3, 1.2,
            "Cómo leer la figura",
            "SPAM no mira el CONTENIDO de la foto, sino el ruido fino: cómo cambia el brillo de cada píxel al "
            "vecino (azul = baja, rojo = sube). El mensaje ±1 se suma a ese ruido (panel 4). SPAM 686-D cuenta "
            "cuántas veces ocurre cada pequeña subida/bajada seguida de otra, en 8 direcciones → 686 números.",
            fondo=FONDO_FRASE, tam=13)
    frase(s, "SPAM no \"ve\" la foto: ve su textura fina, y la resume en 686 números. Ahí es donde el mensaje se delata.")
    notas(s, "Un ejemplo visual de qué es esa 'textura fina'. Panel 1: la foto original, lo que ve el ojo. Panel 2: "
             "lo que mira SPAM; no el contenido, sino la diferencia de brillo entre cada píxel y su vecino —el ruido "
             "fino—, en azul donde baja y rojo donde sube. El recuadro naranjo marca un trozo que amplío. Panel 3: "
             "ese acercamiento en una foto limpia, el ruido natural. Panel 4: el mismo trozo con un mensaje escondido: "
             "el más-menos uno se suma a ese ruido y cambia el patrón. SPAM cuenta cuántas veces ocurre cada pequeña "
             "subida o bajada seguida de otra, en ocho direcciones, y eso da los 686 números con los que el detector "
             "decide. Por eso el mensaje, aunque invisible al ojo, se delata en la textura fina.")

    # ---- 1. Qué demuestra el PoC --------------------------------------------------------------------
    s = nueva(prs, "Qué demuestra esta Prueba de Concepto", PIE)
    tarjetas = [("1 · El pipeline corre completo",
                 "Lectura → normalización → inserción ±1 → SPAM 686-D → detector FLD → métricas, de extremo a "
                 "extremo con 5.167 fotos reales.", AZUL),
                ("2 · La brecha CSM es real y medible",
                 f"Control Kodak {br['control']*100:.0f} % vs. cámaras no vistas {br['no_vistas_media']*100:.0f} % "
                 f"(β = 0.1). Y es heterogénea entre cámaras.", AZUL),
                ("3 · La normalización mueve la aguja",
                 f"BACC media sube de {bacc_cond['ninguna']:.0f} % (sin hacer nada) a "
                 f"{bacc_cond[['coral','jpeg_q75','jpeg_q85']].max():.0f} % con CORAL o JPEG.", AZUL),
                ("4 · El costo es viable",
                 "La corrida completa (10 semillas) se estima en ~10 min en equipo local y ~3 h en Colab "
                 "gratis: una sola vez, perfectamente viable.", AZUL)]
    for i, (tit, txt, col) in enumerate(tarjetas):
        x = 0.5 + (i % 2) * 6.4
        y = 1.3 + (i // 2) * 2.35
        tarjeta(s, x, y, 6.1, 2.1, tit, txt, fondo=col, col_tit="#ffffff", col_txt="#ffffff", tam=14)
    frase(s, "Un PoC prueba que el proyecto es plausible y ejecutable: datos reales, la idea funciona, y los problemas a la vista.")
    notas(s, "En una lámina, lo que esta prueba de concepto deja demostrado. Uno: el pipeline corre completo con "
             "datos reales. Dos: la brecha por cambio de cámara existe y es medible, y es heterogénea. Tres: las "
             "normalizaciones cambian el desempeño. Cuatro: el costo de la corrida completa es viable. Las "
             "siguientes láminas recorren el notebook sección por sección mostrando cada una de estas cuatro cosas.")

    # ---- 2. Cómo corre: reproducibilidad ------------------------------------------------------------
    s = nueva(prs, "Cómo corre: reproducible desde cualquier cuenta (Celdas 1–2)", PIE)
    caja_texto(s, 0.5, 1.4, 5.9, 2.5, "Celda 1 · Ambiente portable",
               "Detecta Colab, clona el repositorio público, instala dependencias y fija la semilla.\n"
               "Cualquiera aprieta \"Run All\" sin configurar nada.", AZUL, tam=14)
    caja_texto(s, 6.9, 1.4, 5.9, 2.5, "Celda 2 · Datos + Dask",
               "Descarga el subconjunto Dresden (5.167 fotos) desde un enlace público y levanta Dask.\n"
               "Hilos, no procesos: el núcleo SPAM es numba nogil.", AQUA, tam=14)
    tarjeta(s, 0.5, 4.25, 12.3, 1.9,
            "Verificado como lo hará quien evalúe",
            "Cloné el repositorio en limpio, la Celda 2 descargó el ZIP de 169 MB desde Drive con gdown y el "
            "notebook completo corrió con \"Run All\" y 0 errores. El requisito de la entrega —ejecutar sin errores "
            "desde una cuenta externa— está cumplido y probado.", fondo=FONDO_FRASE, tam=14)
    frase(s, "Código en GitHub + datos en enlace público + \"Run All\" en Colab = reproducible de verdad.")
    notas(s, "¿Cómo corre? La Celda 1 hace el proyecto portable: detecta si está en Colab, clona el repositorio "
             "público, instala dependencias y fija la semilla. La Celda 2 descarga el subconjunto Dresden —5.167 "
             "portadoras— desde un enlace público y levanta Dask con hilos, no procesos, porque el núcleo de "
             "características es numba y libera el GIL. Lo importante: no lo digo en teoría. Cloné el repo en limpio, "
             "se descargó el ZIP de 169 MB y el notebook corrió completo sin un solo error. El requisito de la "
             "entrega está cumplido y verificado.")

    # ---- 3. Protocolo y datos -----------------------------------------------------------------------
    s = nueva(prs, "El protocolo, con datos reales (Sección 1 del notebook)", PIE)
    filas_investigacion(s, [
        ("Entreno", "Unidades Kodak M1063 0–2 (una sola cámara, una sola vez). El detector no se vuelve a entrenar nunca."),
        ("Control", "Otras unidades Kodak (3–4): mismo modelo, dispositivo distinto. Aísla \"cambiar de dispositivo\" de \"cambiar de modelo\"."),
        ("Prueba", "9 modelos de cámara nunca vistos: Fujifilm, 2 Nikon, Canon, Pentax y 4 Agfa."),
        ("Datos", "Subconjunto Dresden: 5.167 portadoras en gris 256×256, 10 modelos. Descarga pública, reproducible.")],
        AZUL_OSCURO, alto=1.0, sep=0.16)
    frase(s, "El control Kodak es la clave del diseño: separa el efecto del dispositivo del efecto del modelo.")
    notas(s, "El protocolo separa tres roles. Entreno con unidades Kodak 0 a 2. Tengo un control con otras unidades "
             "Kodak, las 3 y 4: mismo modelo, dispositivo distinto. Y pruebo con 9 modelos nuevos. Ese control es "
             "clave: separa el efecto de cambiar de dispositivo del de cambiar de modelo. Son 5.167 fotos reales de "
             "Dresden, en gris y 256×256.")

    # ---- 4. La intervención -------------------------------------------------------------------------
    s = nueva(prs, "La intervención: traducir la imagen, no el detector (Sección 2)", PIE)
    caja_texto(s, 0.5, 1.35, 5.9, 2.5, "A · \"Fotocopiar\" (recomprimir JPEG)",
               "Guardar la foto otra vez en JPEG con calidad fija.\n"
               "Cambia los píxeles: |Δ| medio ≈ 0.7 (Q95) a 1.4 (Q75).", AZUL, tam=14)
    caja_texto(s, 6.9, 1.35, 5.9, 2.5, "B · \"Calibrar\" (CORAL)",
               "No toca la foto: alinea la escala de las características de prueba con las de Kodak.\n"
               "|Δ| sobre la imagen = 0.", AQUA, tam=14)
    tarjeta(s, 0.5, 4.1, 12.3, 1.25,
            "Verificación de la inserción del mensaje",
            "La tasa de cambio β (o \"payload\") es el tamaño del mensaje: con β = 0.1 se cambia exactamente el "
            "10 % de los píxeles en ±1, como debe ser.", fondo="#f0efec", tam=14)
    frase(s, "Normalizo la portadora y recién DESPUÉS inserto el mensaje: recomprimir el stego lo destruiría.", color="#a8431c")
    notas(s, "Aquí verifico las dos piezas de la intervención. Las normalizaciones: mido cuánto cambia cada píxel. "
             "'Ninguna' y CORAL dan 0 —CORAL no toca la imagen, trabaja sobre las características—; recomprimir en "
             "JPEG sí la cambia, más cuanto más baja la calidad. La inserción: con payload 0.1 cambia el 10 % de los "
             "píxeles en ±1, justo lo esperado. Y el orden importa: normalizo la portadora y recién después inserto "
             "el mensaje; si recomprimiera el stego, dañaría el mensaje. Es una decisión de diseño, no un detalle.")

    # ---- 5. Viabilidad y costo ----------------------------------------------------------------------
    s = nueva(prs, "Viabilidad y costo del diseño completo (Sección 3)", PIE)
    tabla_pptx(s, [["Medida", "Equipo local", "Colab gratis (2 hilos)"],
                   ["SPAM 686-D (una foto)", "~1 ms", "~4–5 ms"],
                   ["Extraer 500 fotos (normalizar + insertar + SPAM, en paralelo)", "~0,5 s", "~9 s"],
                   ["Diseño completo (10 semillas × 3 β × 6 cond. × 10 dominios ≈ 631.050 extracciones)",
                    "≈ 10 min", "≈ 3 h"]],
               0.5, 1.4, 12.3, anchos=[6.5, 2.9, 2.9], tam=14)
    vinetas(s, ["El costo depende del equipo: la celda imprime el número donde corra. En Colab gratis la corrida "
                "completa toma ~3 h; en un equipo local más rápido, ~10 min. Es de una sola vez → viable en ambos",
                "Por eso el PoC usa una grilla reducida (1 semilla, 300 fotos de entreno, 60 por dominio): "
                "corre en ~1–2 min y se puede mostrar en vivo",
                "SPAM 686-D = cada foto se resume en 686 números que miden su textura fina",
                "Eficiencia: numba (nogil) + numpy vectorizado + Dask con hilos"],
            y=4.05, h=2.1, tam=14)
    frase(s, "Medir el costo es parte del plan: la corrida completa cabe en Colab (~3 h) o en minutos en un equipo local.")
    notas(s, "El detector usa SPAM, un vector de 686 dimensiones. Compilado con numba corre en ~1 ms por imagen en "
             "un equipo local y ~4 a 5 ms en Colab gratis. Con eso estimo el costo del diseño completo: unas 631 mil "
             "extracciones, cerca de 10 minutos en equipo local o unas 3 horas en Colab gratis; la celda imprime el "
             "número del equipo donde corra. Importante: es una corrida de una sola vez, así que en cualquiera de los "
             "dos es viable. Este número es parte del plan y explica por qué el PoC usa una grilla reducida.")

    # ---- 6. Resultado 1: la brecha CSM --------------------------------------------------------------
    s = nueva(prs, "Resultado 1: la brecha CSM existe y es heterogénea (Sección 4)", PIE)
    s.shapes.add_picture(str(dir_fig / "e2_brecha.png"), Inches(0.4), Inches(1.25), height=Inches(4.85))
    tarjeta(s, 8.45, 1.2, 4.65, 1.95,
            "Cómo leer este gráfico",
            "Cada barra es una cámara. El largo = cuánto acierta el detector (BACC). La línea cortada en 50 % "
            "es el azar: ahí el detector ya no sirve, es como lanzar una moneda. El detector se entrenó solo con "
            "la Kodak y aquí se prueba en cámaras que nunca vio.", fondo=FONDO_FRASE, tam=12)
    vinetas(s, ["La barra de arriba es la MISMA Kodak (otra unidad): casi no pierde → el problema es cambiar de "
                "MODELO de cámara, no de aparato",
                f"Canon Ixus55 se desploma al azar: acusa de llevar mensaje a casi TODAS las fotos limpias "
                f"(falsa alarma = {fpr.get('Canon Ixus55', float('nan'))*100:.0f} %)",
                "Nikon, en cambio, casi no pierde → el daño es MUY desigual de una cámara a otra",
                "Por eso medimos cámara por cámara (9 cámaras), no foto por foto"],
            x=8.45, y=3.25, w=4.65, h=2.85, tam=13)
    frase(s, "Mismo detector, otra cámara: puede caer de 98 % a 50 % de acierto (50 % = azar), casi siempre por falsas alarmas.",
          color="#a8431c", tam=15)
    notas(s, "Esta es la evidencia central, primera parte. La brecha CSM existe y es medible: en payload 0.1 el "
             "control Kodak llega a 0.98, pero las cámaras no vistas promedian 0.82. Y es muy heterogénea: Canon "
             "Ixus55 se va a azar, con FPR de 1 —marca todas las limpias como stego—, Agfa DC-733s y Pentax W60 "
             "también sufren, mientras Nikon casi no pierde. Por eso la unidad de análisis es la cámara, no la "
             "imagen. Y el error es casi todo falsas alarmas, igual que vi con SRNet en la tesis.")

    # ---- 7. Resultado 2: las normalizaciones mueven la aguja ----------------------------------------
    s = nueva(prs, "Resultado 2: la normalización mueve la aguja (Sección 4)", PIE)
    s.shapes.add_picture(str(dir_fig / "poc_heatmap_beta01.png"), Inches(0.4), Inches(1.15), height=Inches(4.0))
    tarjeta(s, 0.4, 5.35, 8.1, 0.85,
            "Cómo leer el mapa de calor",
            "Cada fila es una cámara; cada columna, una forma de \"traducir\" la foto antes de revisarla. El color "
            "es el acierto: verde = alto, rojo = bajo. Lo bueno es ver que el rojo se vuelve verde al traducir.",
            fondo=FONDO_FRASE, tam=11)
    filas = [["Qué le hago a la foto", "Acierto medio"]]
    for c in COND_ORDEN:
        if c in bacc_cond.index:
            filas.append([COND_NOMBRE[c], f"{bacc_cond[c]:.0f} %"])
    tabla_pptx(s, filas, 8.7, 1.3, 4.1, anchos=[2.7, 1.4], tam=13)
    texto(s, 8.7, 4.6, 4.1, 1.6,
          [("Promedio de las 9 cámaras no vistas, mensaje mediano (β = 0,1): \"sin hacer nada\" es lo más bajo; "
            "traducir la foto sube el acierto.", 12, False, TXT),
           ("Con mensajes chicos (β = 0,05) CORAL es el mejor. No es magia: hay cámaras donde aún cuesta, "
            "y eso lo cierra la corrida completa (E3).", 12, False, TXT)])
    frase(s, "Traducir la foto antes de revisarla recupera acierto: sube donde hay brecha y casi no estorba donde no la hay.")
    notas(s, "Segunda parte de la evidencia. Las normalizaciones cambian el desempeño: la BACC media sube de 0.84 "
             "sin hacer nada a 0.90–0.92 con CORAL o JPEG; y a payload bajo CORAL pasa a ser claramente el mejor. El "
             "heatmap muestra cámara por cámara y condición por condición dónde ayuda. El resultado no es trivial: "
             "hay cámaras donde cuesta. Eso es justo lo que el experimento completo debe resolver con potencia.")

    # ---- 8. Hipótesis H1–H3 -------------------------------------------------------------------------
    s = nueva(prs, "Las hipótesis corren... sin potencia aún (Sección 5)", PIE)
    tabla_pptx(s, [["Lo que afirma la hipótesis", "Prueba", "Resultado en el PoC (1 semilla)"],
                   ["H1 · recomprimir la foto en JPEG Q85 sube el acierto", "Wilcoxon",
                    f"mejora típica +{h1['mediana_delta']*100:.0f} pp, p = {h1['p']:.2f} (aún no significativo)"],
                   ["H2 · da lo mismo la tabla JPEG de Kodak que una estándar", "TOST",
                    f"p = {h2['p']:.2f} (no concluyente)"],
                   ["H3 · mientras más grande el mensaje, más ayuda normalizar", "Page",
                    f"p = {h3['p']:.3f}; con Holm {holm['H3']:.3f}"]],
               0.5, 1.35, 12.3, anchos=[5.6, 1.5, 5.2], tam=13)
    tarjeta(s, 0.5, 4.2, 12.3, 2.0,
            "Lo que esta sección demuestra (y lo que no)",
            "Cada hipótesis se revisa con una prueba estadística estándar (Wilcoxon, TOST, Page comparan los "
            "resultados y dicen si el patrón es real o pura casualidad; Holm ajusta por hacer varias pruebas a "
            "la vez). Todo eso ya está programado y corre. Lo que falta es POTENCIA: el PoC usa 1 \"semilla\" "
            "(un solo sorteo de las fotos) y no alcanza para concluir; la corrida confirmatoria usa 10 semillas "
            "nuevas en la Entrega 3.\n"
            "(pp = puntos porcentuales · p = probabilidad de que el resultado sea pura casualidad; se busca "
            "p < 0,05, o sea menos de 5 % de azar)",
            fondo=FONDO_FRASE, tam=12)
    frase(s, "Aquí no afirmo nada: verifico que el código de las hipótesis funciona. Las conclusiones van en E3.")
    notas(s, "Acá conecto con las tres hipótesis preregistradas. Importante: esto corre sólo para verificar que el "
             "código estadístico funciona; el PoC tiene una sola semilla, no tiene potencia, así que no afirmo nada. "
             "H1, recomprimir a Q85 sube el acierto: Wilcoxon da una mejora mediana y p = 0.08, la misma señal del "
             "piloto de la Entrega 1, aún no significativa. H2, con TOST, no concluyente. H3, que la mejora crece "
             "con el payload: Page da p = 0.02, pero con Holm queda en 0.06. O sea: el aparato de prueba está "
             "completo y corre; lo único que falta es potencia estadística, que llega con las 10 semillas de la E3.")

    # ---- 9. Problemas detectados --------------------------------------------------------------------
    s = nueva(prs, "Problemas detectados y decisiones (Sección 6)", PIE)
    vinetas(s, ["Velocidad: al repartir el trabajo en procesos separados, el programa recompilaba su código en "
                "cada uno y tardaba más de 10 min → lo repartí en \"hilos\" (comparten memoria) y se acabó la espera",
                "Velocidad 2: un cálculo de CORAL costaba ~1,6 s cada vez → lo reescribí con un método equivalente "
                "mucho más rápido y dejando precalculado lo que se repite",
                "Método: como el daño es tan distinto entre cámaras, decidí medir cámara por cámara (9 cámaras), "
                "y no mezclar todas las fotos en un único número que esconde las diferencias",
                "Hallazgo: casi todos los errores son falsas alarmas (acusar fotos limpias), el mismo patrón que vi "
                "con una red neuronal (SRNet) en mi tesis"],
            y=1.5, h=3.0, tam=15)
    tarjeta(s, 0.5, 4.75, 12.3, 1.3,
            "¿Para qué sirve encontrar esto ahora?",
            "Para eso mismo es una Prueba de Concepto: destapar los problemas temprano, barato y con datos reales, "
            "antes de la corrida grande. Los cuatro ya están resueltos o acotados.", fondo="#f0efec", tam=14)
    frase(s, "Los problemas de un PoC son buenas noticias: aparecen ahora, cuando corregirlos todavía es barato.")
    notas(s, "Un PoC también sirve para encontrar los problemas temprano, y encontré varios. Uno: Dask con procesos "
             "recompilaba numba en cada worker y el piloto pasaba de 10 minutos; cambié a hilos, porque el núcleo es "
             "nogil. Dos: CORAL con fractional_matrix_power costaba 1.6 segundos por llamada; lo reemplacé por eigh "
             "y precalculo la raíz de la covarianza. Tres: la brecha heterogénea fija la decisión de analizar por "
             "cámara. Cuatro: el error es casi todo falsas alarmas, igual que con SRNet en mi tesis.")

    # ---- 10. Plan -----------------------------------------------------------------------------------
    s = nueva(prs, "Plan de trabajo", PIE)
    caja_texto(s, 0.5, 1.5, 3.95, 3.4, "Entrega 3 · 8 dic",
               "Corrida completa:\n10 semillas nuevas × 3 β × 6 condiciones × 10 cámaras.\n"
               "Pruebas de hipótesis con potencia (H1–H3) + reporte parcial.", AZUL, tam=14)
    caja_texto(s, 4.65, 1.5, 3.95, 3.4, "Entrega 4 · 15 dic",
               "Prototipo final:\nrobustez (2.º detector),\ncaso en que la recompresión también daña el mensaje,\n"
               "tests exhaustivos + reporte final.", AQUA, tam=14)
    caja_texto(s, 8.8, 1.5, 4.0, 3.4, "Hoy (Entrega 2)",
               "PoC listo y verificado:\ncódigo en GitHub,\ndatos públicos,\n\"Run All\" externo sin errores.",
               NARANJA, tam=14)
    frase(s, "El PoC demuestra que el proyecto es plausible y ejecutable. Lo que falta es potencia y robustez.")
    notas(s, "En resumen: el PoC demuestra que el proyecto es plausible y ejecutable de punta a punta con datos "
             "reales; la brecha CSM está medida y las normalizaciones mueven la aguja. El plan: Entrega 3, corrida "
             "completa con 10 semillas y las pruebas de hipótesis con potencia; Entrega 4, robustez, el caso en que "
             "la recompresión también daña el mensaje, y el reporte final.")

    # ---- ANEXO: qué imprime cada celda y qué significa ---------------------------------------------
    s = nueva(prs, "Anexo · Qué imprime cada celda del notebook y qué significa", PIE)
    tarjeta(s, 0.5, 1.7, 12.3, 1.7,
            "Guía de lectura de la salida real (Run All en Colab, 1 dic 2026)",
            "Las próximas láminas muestran, tal como aparece en el notebook, lo que imprime cada celda y qué "
            "significa cada número. Sirven de respaldo para seguir la ejecución en vivo y responder preguntas.",
            fondo=FONDO_FRASE, tam=15)
    frase(s, "Mismo orden del notebook: Celdas 1–2 · Secciones 1–2 · Sección 3 · Sección 5.")
    notas(s, "Para poder seguir la ejecución en vivo, agrego un anexo que recorre la salida real del Run All en "
             "Colab, celda por celda, explicando qué significa cada número que aparece en pantalla.")

    # Anexo 1 · Celdas 1–2
    s = nueva(prs, "Anexo · Celdas 1–2: ambiente portable y datos reales", PIE)
    salida_consola(s, 0.5, 1.25, 6.7, 4.95, [
        "Cloning into 'exp-computacional-proyecto'...",
        "Ambiente listo. Directorio: /content/...",
        "",
        "Descargando dataset reproducible...",
        "169M/169M [00:20<00:00, 8.11MB/s]",
        "Cliente Dask: processes=1 threads=2, 12.67 GiB",
        "",
        "camara                imagenes",
        "Agfa_DC-504            169",
        "Agfa_DC-733s           281",
        "Agfa_Sensor505-x       172",
        "Agfa_Sensor530s        372",
        "Canon_Ixus55           224",
        "FujiFilm_FinePixJ50    630",
        "Kodak_M1063           2391",
        "Nikon_D70              369",
        "Nikon_D70s             367",
        "Pentax_OptioW60        192",
    ], tam=10)
    vinetas(s, ["\"Ambiente listo\" = clonó el repo público e instaló dependencias → cualquiera aprieta Run All",
                "Bajó el ZIP de 169 MB desde Drive público: reproducible desde una cuenta externa",
                "Dask con 1 proceso y 2 hilos: paraleliza sin recompilar numba en cada worker",
                "La tabla = cuántas fotos aporta cada cámara (5.167 en total). Kodak domina porque es la fuente "
                "de entrenamiento; las Agfa son las más escasas"],
            x=7.4, y=1.25, w=5.7, h=4.95, tam=13)
    frase(s, "Dos celdas y el proyecto queda listo con 5.167 fotos reales, sin configurar nada.")
    notas(s, "Celdas 1 y 2. La 1 clona el repo e instala todo: 'Ambiente listo'. La 2 descarga el ZIP de 169 MB, "
             "levanta Dask con hilos e imprime cuántas fotos hay por cámara: 5.167 en total, con Kodak dominando "
             "porque es la cámara de entrenamiento.")

    # Anexo 2 · Secciones 1–2
    s = nueva(prs, "Anexo · Secciones 1–2: partición de datos e intervención", PIE)
    salida_consola(s, 0.5, 1.25, 6.7, 4.95, [
        "train: 300  {'Kodak (control)': 60,",
        "            'Canon Ixus55': 60, ... }",
        "",
        "ninguna           |Δ| medio = 0.000",
        "jpeg_q95          |Δ| medio = 0.732",
        "jpeg_q85          |Δ| medio = 1.178",
        "jpeg_q75          |Δ| medio = 1.378",
        "jpeg_tabla_kodak  |Δ| medio = 1.137",
        "coral             |Δ| medio = 0.000",
        "",
        "fracción de píxeles cambiados",
        "            con β=0.1: 0.1018",
    ], tam=11)
    vinetas(s, ["train / dominios = el reparto: 300 fotos de entreno (Kodak) y 60 por cada cámara de prueba",
                "|Δ| medio = cuánto cambia cada píxel al \"traducir\" la foto",
                "\"ninguna\" y CORAL dan 0 → CORAL no toca la imagen, trabaja sobre las características",
                "JPEG sí cambia la foto, más cuanto más baja la calidad (Q95 0,73 → Q75 1,38)",
                "0,1018 ≈ 10 % → el mensaje con β=0,1 cambia exactamente el 10 % de los píxeles en ±1, como se diseñó"],
            x=7.4, y=1.25, w=5.7, h=4.95, tam=13)
    frase(s, "Se verifica que CORAL no altera la imagen, que JPEG sí, y que el mensaje pesa lo que debe pesar.")
    notas(s, "Secciones 1 y 2. Primero el reparto: 300 fotos de entrenamiento Kodak y 60 por cada cámara de prueba. "
             "Luego el |Δ| medio, cuánto cambia cada píxel al traducir: cero para 'ninguna' y CORAL, y creciente para "
             "JPEG según baja la calidad. Y al final, 0,1018: el mensaje con beta 0,1 cambia el 10 % de los píxeles, "
             "justo lo esperado.")

    # Anexo 3 · Sección 3 (costo)
    s = nueva(prs, "Anexo · Sección 3: el costo (lo que depende del equipo)", PIE)
    salida_consola(s, 0.5, 1.5, 12.3, 1.75, [
        "SPAM numba: 4.48 ms/imagen",
        "Dask (500 imágenes, normalización + inserción + SPAM): 8.7 s -> (500, 686)",
        "Diseño completo ≈ 631,050 extracciones ≈ 182 min con este hardware",
    ], tam=13)
    vinetas(s, ["4,48 ms/imagen = lo que tarda SPAM en resumir una foto en 686 números (en Colab; ~1 ms en equipo local)",
                "8,7 s por 500 fotos; la forma (500, 686) = 500 fotos × 686 características: la matriz que alimenta al detector",
                "182 min = estimación del diseño COMPLETO en Colab (≈ 10 min en equipo local). La celda imprime el "
                "número del equipo donde corra",
                "Es una corrida de una sola vez → viable; por eso el PoC usa la grilla reducida (corre en ~1–2 min)"],
            y=3.65, h=2.5, tam=15)
    frase(s, "El (500, 686) y los milisegundos confirman que el motor funciona; los minutos, que el plan es viable.")
    notas(s, "Sección 3, el costo. SPAM tarda 4,48 ms por foto en Colab, cerca de 1 ms en equipo local. Extraer 500 "
             "fotos da una matriz de 500 por 686: 500 fotos, cada una resumida en 686 números. Y la estimación del "
             "diseño completo: 182 minutos en Colab, unos 10 en equipo local. La celda imprime el número del equipo "
             "donde corra; en cualquier caso es una corrida única y viable.")

    # Anexo 4 · Sección 5 (brecha e hipótesis)
    s = nueva(prs, "Anexo · Sección 5: brecha e hipótesis (la salida más densa)", PIE)
    salida_consola(s, 0.5, 1.2, 7.1, 5.0, [
        "brecha_csm",
        " β=0.05: control 0.983 | no_vistas 0.686 | min 0.500",
        " β=0.1 : control 0.983 | no_vistas 0.819 | min 0.500",
        " β=0.4 : control 1.000 | no_vistas 0.910 | min 0.575",
        "",
        "H1  mediana_delta +0.050  p=0.082",
        "    IC95 boot (0.012, 0.181)",
        "H2  media_delta -0.015  margen 0.02  p=0.448",
        "H3  L=117  p=0.021",
        "    delta por β: 0.05->0.026 0.1->0.089 0.4->0.076",
        "holm  H1 0.164 | H2 0.448 | H3 0.064",
    ], tam=10)
    vinetas(s, ["brecha_csm: por cada β, acierto del control vs promedio de cámaras no vistas y el peor caso (min). "
                "La brecha es mayor con mensajes chicos: a β=0,05 alguna cámara cae a 0,50 (azar)",
                "H1 (Wilcoxon): recomprimir Q85 mejora +5 pp en mediana, p=0,082 → señal, aún NO significativa",
                "H2 (TOST): p=0,448 → no concluyente (no se puede afirmar equivalencia)",
                "H3 (Page): p=0,021, pero con Holm (corrige por hacer 3 pruebas) sube a 0,064 → ya no significativo",
                "holm = los p corregidos. Todo el código corre; lo que falta es POTENCIA (1 sola semilla)"],
            x=7.9, y=1.2, w=5.2, h=5.0, tam=12)
    frase(s, "Los números existen y el código corre; con 1 semilla todavía no concluyen. La potencia llega en E3.")
    notas(s, "Sección 5, la salida más densa. brecha_csm da, por cada tamaño de mensaje, el acierto del control "
             "frente al promedio de cámaras no vistas y el peor caso. Se ve que la brecha es mayor con mensajes "
             "chicos. Luego las tres hipótesis con sus pruebas: H1 Wilcoxon con p 0,08, H2 TOST no concluyente, H3 "
             "Page con 0,02 que sube a 0,06 con Holm. Y holm, los p corregidos. El mensaje: el código corre; falta "
             "potencia, que llega con las 10 semillas de la Entrega 3.")

    # ---- Cierre: lámina 'triángulo' de la plantilla -------------------------------------------------
    texto(triangulo, 6.3, 2.6, 6.5, 2.4,
          [("Gracias", 44, True, AZUL_OSCURO), ("¿Preguntas?", 30, False, AZUL),
           ("Experimentación Computacional · Módulo 3 · Entrega 2", 14, False, TXT2)])
    notas(triangulo, "Gracias, quedo atento a preguntas. Si quieren, muestro el notebook corriendo en vivo en Colab.")
    mover_lamina(prs, triangulo, len(prs.slides._sldIdLst) - 1)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega2_Modulo3_USACH.pptx"
    prs.save(destino)
    print("Presentación:", destino, "·", len(prs.slides._sldIdLst), "láminas")


if __name__ == "__main__":
    main()
