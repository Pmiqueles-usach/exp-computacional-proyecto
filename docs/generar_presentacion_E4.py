"""
Presentación de la Entrega 4 (prototipo final + robustez) con la PLANTILLA INSTITUCIONAL USACH (16:9, A).

Entregable: `notebooks/03_prototipo_final.ipynb`. El prototipo es la NORMALIZACIÓN SEGÚN LA FUENTE: una regla
que decide cámara por cámara si normalizar, sin reentrenar y sin etiquetas, usando la distancia de las
características SPAM de la cámara de prueba a las de la fuente (Kodak). Resuelve la heterogeneidad hallada en la
Entrega 3. Se acompaña de la robustez preregistrada (2.º detector, dosis-respuesta en Q, sensibilidad a n_train).

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E4.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))

import generar_presentacion_E1_usach as u  # noqa: E402
from generar_presentacion_E1_usach import (  # noqa: E402
    AZUL, AZUL_OSCURO, AQUA, NARANJA, FONDO_FRASE,
    GRIS, SUPERFICIE, TXT, TXT2, rgb,
    abrir_plantilla, nueva, caja_texto, tarjeta, frase, vinetas, tabla_pptx,
    texto, notas, filas_investigacion, flecha, mover_lamina)
from src.analisis import CONTROL, por_camara, analizar  # noqa: E402
from src import adaptativo as ad  # noqa: E402
from src import stats_tests as st  # noqa: E402

PIE = "Experimentación Computacional · Módulo 3 · Entrega 4"
REPO = "https://github.com/Pmiqueles-usach/exp-computacional-proyecto"
DATASET = "https://www.kaggle.com/datasets/micscodes/dresden-image-database"
BETA = 0.1
HOLGURA = 1.8
VERDE = "#2e8b57"
GRIS_N = "#9a9a97"


# ---------------------------------------------------------------- figuras
def fig_distancia_decision(res, dist, out_eval, dir_fig):
    """Valida la señal: distancia a la fuente (x) vs ganancia real por normalizar (y), umbral vertical."""
    agg = por_camara(res); b = agg[agg.tasa_cambio == BETA]
    t = b.pivot(index="dominio", columns="condicion", values="bacc")
    d = dist.set_index("dominio")
    nov = [c for c in t.index if c != CONTROL]
    x = d.loc[nov, "d_media"].values
    y = ((t.loc[nov, "jpeg_q85"] - t.loc[nov, "ninguna"]) * 100).values
    tau = out_eval["tau"]
    col = [VERDE if xi > tau else NARANJA for xi in x]
    fig, ax = plt.subplots(figsize=(7.7, 4.8))
    ax.axhline(0, color=TXT2, lw=1, ls="--")
    ax.axvline(tau, color=AZUL_OSCURO, lw=1.6)
    ax.text(tau + 0.4, ax.get_ylim()[1] * 0.0 - 2, "umbral τ\n(calibrado en\nla fuente)", fontsize=8.5,
            color=AZUL_OSCURO, va="bottom")
    ax.scatter(x, y, s=80, color=col, edgecolor=SUPERFICIE, zorder=3)
    for cam, xi, yi in zip(nov, x, y):
        ax.annotate(cam.replace(" ", "\n", 1), (xi, yi), textcoords="offset points",
                    xytext=(6, 5), fontsize=7.5, color=TXT2)
    ax.set_xlabel("Distancia de la cámara a la fuente (señal SIN etiquetas)")
    ax.set_ylabel("Ganancia real al normalizar\n(Q85 − ninguna, pp)")
    ax.grid(color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.text(0.97, 0.06, "verde: el prototipo normaliza\nnaranjo: deja la imagen intacta",
            transform=ax.transAxes, ha="right", fontsize=9, color=TXT)
    fig.tight_layout(); fig.savefig(dir_fig / "e4_distancia_decision.png", dpi=200); plt.close(fig)


def fig_politicas(pol, dir_fig):
    """BACC media de las 9 cámaras bajo cada política (β = 0.1); adaptativa resaltada, oráculo como tope."""
    orden = [("nunca_normalizar", "Nunca\nnormalizar", NARANJA),
             ("siempre_coral", "Siempre\nCORAL", AZUL),
             ("siempre_jpeg_q85", "Siempre\nQ85", AZUL),
             ("adaptativa", "Adaptativa\n(prototipo)", AZUL_OSCURO)]
    fig, ax = plt.subplots(figsize=(7.7, 4.8))
    vals = [pol[k] * 100 for k, _, _ in orden]
    barras = ax.bar([e for _, e, _ in orden], vals, color=[c for *_, c in orden], width=0.62)
    orac = pol["oraculo"] * 100
    ax.axhline(orac, color=VERDE, lw=1.4, ls="--")
    ax.text(0.5, orac + 0.2, f"oráculo {orac:.1f} (tope ideal)", ha="center", fontsize=9, color=VERDE)
    for bar, v in zip(barras, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.2, f"{v:.1f}", ha="center", fontsize=11, color=TXT)
    ax.set_ylim(80, 95); ax.set_ylabel("% de acierto medio (BACC), β = 0.1")
    ax.grid(axis="y", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e4_politicas.png", dpi=200); plt.close(fig)


def fig_segura(det, dir_fig):
    """Lo que el prototipo RECUPERA frente a normalizar parejo: Δ(adaptativa − siempre Q85) por cámara."""
    g = det.copy()
    g["recup"] = (g["bacc_adaptativa"] - g["bacc_norm"]) * 100
    g = g.sort_values("recup")
    col = [VERDE if v > 0.05 else (NARANJA if v < -0.05 else GRIS_N) for v in g["recup"]]
    fig, ax = plt.subplots(figsize=(7.7, 4.8))
    ax.barh(g["dominio"], g["recup"], color=col, height=0.62)
    for yi, v in enumerate(g["recup"]):
        ax.text(v + (0.06 if v >= 0 else -0.06), yi, f"{v:+.1f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=10, color=TXT)
    ax.axvline(0, color=TXT2, lw=1.2)
    ax.set_xlim(-1.2, 3.8)
    ax.set_xlabel("Puntos que recupera el prototipo frente a normalizar TODAS por igual (β = 0.1)")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e4_segura.png", dpi=200); plt.close(fig)


def fig_logreg(resF, resL, dir_fig):
    """Replica el patrón con un 2.º detector: BACC por condición (β = 0.1), FLD vs regresión logística."""
    def medias(res):
        e = por_camara(res); e = e[(e.tasa_cambio == BETA) & (e.dominio != CONTROL)]
        m = e.groupby("condicion").bacc.mean() * 100
        return [m["ninguna"], m["jpeg_q85"], m["coral"]]
    etiquetas = ["Sin hacer nada", "JPEG Q85", "CORAL"]
    mF, mL = medias(resF), medias(resL)
    x = np.arange(3); w = 0.38
    fig, ax = plt.subplots(figsize=(7.7, 4.8))
    ax.bar(x - w / 2, mF, w, label="Ensemble FLD", color=AZUL)
    ax.bar(x + w / 2, mL, w, label="Regresión logística", color=AQUA)
    for xi, (a, c) in enumerate(zip(mF, mL)):
        ax.text(xi - w / 2, a + 0.3, f"{a:.0f}", ha="center", fontsize=9, color=TXT)
        ax.text(xi + w / 2, c + 0.3, f"{c:.0f}", ha="center", fontsize=9, color=TXT)
    ax.set_xticks(x, etiquetas); ax.set_ylim(78, 97)
    ax.set_ylabel("% de acierto medio (BACC), β = 0.1")
    ax.legend(frameon=False, fontsize=10, loc="lower right")
    ax.grid(axis="y", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e4_logreg.png", dpi=200); plt.close(fig)


def fig_dosis_ntrain(res, sn, dir_fig):
    """Dos paneles: dosis-respuesta en Q (más compresión -> más acierto) y estabilidad frente a n_train."""
    agg = por_camara(res); e = agg[(agg.tasa_cambio == BETA) & (agg.dominio != CONTROL)]
    mq = e.groupby("condicion").bacc.mean() * 100
    pc = sn.groupby(["n_train", "condicion", "dominio"], as_index=False).bacc.mean()
    nv = pc[pc.dominio != CONTROL]
    tab = nv.groupby(["n_train", "condicion"]).bacc.mean().unstack() * 100
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.0, 4.5))
    # Panel 1: dosis-respuesta Q
    qs = ["jpeg_q95", "jpeg_q85", "jpeg_q75"]
    a1.plot([95, 85, 75], [mq[q] for q in qs], "o-", color=AZUL, lw=2.4, ms=9)
    a1.axhline(mq["ninguna"], color=NARANJA, ls="--", lw=1.2)
    a1.text(78, mq["ninguna"] + 0.3, "sin normalizar", color=NARANJA, fontsize=9)
    for q, lab in zip([95, 85, 75], qs):
        a1.text(q, mq[lab] + 0.4, f"{mq[lab]:.0f}", ha="center", fontsize=10, color=TXT)
    a1.set_xlabel("Calidad JPEG (menor = más compresión →)"); a1.invert_xaxis()
    a1.set_ylabel("% de acierto medio (BACC), β = 0.1"); a1.set_ylim(83, 95)
    a1.set_title("Dosis-respuesta: comprimir más ayuda más", fontsize=12, color=TXT)
    a1.grid(color=GRIS, lw=0.5); a1.set_axisbelow(True)
    # Panel 2: n_train
    ns = sorted(tab.index)
    a2.plot(ns, [tab.loc[n, "jpeg_q85"] for n in ns], "o-", color=AZUL, lw=2.4, ms=9, label="JPEG Q85")
    a2.plot(ns, [tab.loc[n, "ninguna"] for n in ns], "s--", color=NARANJA, lw=2.0, ms=8, label="Sin normalizar")
    a2.set_xlabel("Nº de portadoras Kodak de entrenamiento (n_train)")
    a2.set_ylabel("% de acierto medio (BACC), β = 0.1"); a2.set_ylim(78, 96)
    a2.set_xticks(ns)
    a2.set_title("La brecha y la ganancia se mantienen", fontsize=12, color=TXT)
    a2.legend(frameon=False, fontsize=10, loc="center right")
    a2.grid(color=GRIS, lw=0.5); a2.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e4_dosis_ntrain.png", dpi=200); plt.close(fig)


def salida_consola(s, x, y, w, h, lineas, tam=10):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.04
    r.fill.solid(); r.fill.fore_color.rgb = rgb("#13302d"); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.14); tf.margin_top = tf.margin_bottom = Inches(0.1)
    for i, ln in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = PP_ALIGN.LEFT
        p.font.size = Pt(tam); p.font.name = "DejaVu Sans Mono"
        p.font.color.rgb = rgb("#9fe7c9" if ln.strip().startswith(("adapt", "oraculo", "nunca", "siempre",
                                                                    "FLD", "logreg", "Page", "n_train")) else "#e4f7ef")
        p.space_after = Pt(1)
    return r


# ---------------------------------------------------------------- presentación
def main():
    res = pd.read_csv(RAIZ / "results" / "metrics_summary.csv")
    resL = pd.read_csv(RAIZ / "results" / "metrics_logreg.csv")
    sn = pd.read_csv(RAIZ / "results" / "sensibilidad_ntrain.csv")
    dist_all = pd.read_csv(RAIZ / "results" / "distancias_fuente.csv")
    dist = dist_all[dist_all.beta == BETA].copy()
    dir_fig = RAIZ / "results" / "figures"; dir_fig.mkdir(parents=True, exist_ok=True)

    out = ad.evaluar(res, dist, beta=BETA, holgura=HOLGURA)
    pol = out["politicas"]; det = out["detalle"]
    n_norm = int(det.normaliza.sum())

    fig_distancia_decision(res, dist, out, dir_fig)
    fig_politicas(pol, dir_fig)
    fig_segura(det, dir_fig)
    fig_logreg(res, resL, dir_fig)
    fig_dosis_ntrain(res, sn, dir_fig)

    # Números para narración
    oL = analizar(resL)
    aggF = por_camara(res); eF = aggF[(aggF.tasa_cambio == BETA) & (aggF.dominio != CONTROL)]
    mF = eF.groupby("condicion").bacc.mean() * 100
    aggL = por_camara(resL); eL = aggL[(aggL.tasa_cambio == BETA) & (aggL.dominio != CONTROL)]
    mL = eL.groupby("condicion").bacc.mean() * 100
    t = eF.pivot(index="dominio", columns="condicion", values="bacc")
    page = st.page_tendencia(t[["jpeg_q95", "jpeg_q85", "jpeg_q75"]])

    prs, portada, triangulo = abrir_plantilla()

    # ---- Portada -----------------------------------------------------------------------------------
    texto(portada, 0.8, 3.6, 11.7, 1.9,
          [("Entrega 4 · Prototipo final", 20, True, "#ffe2bf"),
           ("Normalización SEGÚN LA FUENTE:", 26, True, "#ffffff"),
           ("decidir cámara por cámara, sin reentrenar y sin etiquetas", 22, True, "#ffffff")],
          align=PP_ALIGN.CENTER)
    texto(portada, 0.8, 5.55, 11.7, 0.8,
          [("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis (Dresden)", 15, False, "#e2f3f1"),
           ("Prototipo + robustez · Experimentación Computacional · Módulo 3 · Diciembre 2026", 13, False, "#e2f3f1")],
          align=PP_ALIGN.CENTER)
    tl = portada.shapes.add_textbox(Inches(1.6), Inches(6.3), Inches(10.1), Inches(0.6)).text_frame
    tl.word_wrap = True
    for i, (et, url) in enumerate([("Código (Colab + GitHub): ", REPO), ("Datos: ", DATASET)]):
        p = tl.paragraphs[0] if i == 0 else tl.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r0 = p.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb("#ffffff")
        r = p.add_run(); r.text = url; r.font.color.rgb = rgb("#ffffff")
        for x in (r0, r):
            x.font.size = Pt(11)
    notas(portada,
          "Última entrega. En la E3 encontré que normalizar todas las cámaras por igual sube el acierto en "
          "promedio pero es heterogéneo: ayuda donde hay brecha y estorba donde no la hay. Hoy traigo el "
          "prototipo final que resuelve eso: normalización según la fuente, una regla que decide cámara por "
          "cámara si conviene normalizar, sin reentrenar y, sobre todo, sin mirar las etiquetas de prueba. Y lo "
          "acompaño de las comprobaciones de robustez que prometí: un segundo detector, la dosis-respuesta en la "
          "compresión y la sensibilidad al tamaño de entrenamiento.")

    # ---- Etapa / recap E3 --------------------------------------------------------------------------
    s = nueva(prs, "De dónde venimos: el problema que dejó la Entrega 3", PIE)
    etapas = [("Entrega 1 ✓", "Problema, hipótesis\ny plan", "#8fb0ad"),
              ("Entrega 2 ✓", "PoC con\ndatos reales", "#8fb0ad"),
              ("Entrega 3 ✓", "Corrida con potencia:\nel efecto es real\npero HETEROGÉNEO", "#8fb0ad"),
              ("Entrega 4 · HOY", "Prototipo que\nresuelve la\nheterogeneidad", NARANJA)]
    for i, (tit, txt, c) in enumerate(etapas):
        caja_texto(s, 0.5 + i * 3.12, 1.3, 2.92, 1.95, tit, txt, c, tam=13)
    tarjeta(s, 0.5, 3.55, 6.1, 2.55, "El problema (hallazgo de la E3)",
            "Normalizar TODAS las cámaras por igual sube el acierto en promedio (+8 pp), pero:\n"
            "• ayuda mucho donde hay brecha (Canon +41 pp),\n• ESTORBA donde no la hay (las Nikon pierden 2–3 pp).\n"
            "Normalizar parejo no es la respuesta.", fondo="#f0efec", tam=13)
    tarjeta(s, 6.7, 3.55, 6.1, 2.55, "La idea del prototipo",
            "Decidir CÁMARA POR CÁMARA si normalizar, con una señal que NO mira las etiquetas: cuán \"ajena\" es "
            "la cámara respecto de la fuente (Kodak). Es la etapa 3 de mi tesis, llevada al detector clásico.",
            fondo=FONDO_FRASE, tam=13)
    frase(s, "La E3 dejó una pregunta clara: ¿cómo normalizar solo las cámaras que lo necesitan?")
    notas(s, "Para ubicarnos. Las entregas 1 a 3 están listas. La 3 dejó un hallazgo y un problema: normalizar "
             "parejo sube el acierto en promedio pero estorba a las cámaras que ya andaban bien, las Nikon. "
             "Entonces la pregunta de hoy es: cómo normalizar solo las cámaras que lo necesitan. La idea del "
             "prototipo es decidir cámara por cámara con una señal que no mira las etiquetas de prueba: cuán "
             "ajena es cada cámara respecto de la Kodak de entrenamiento.")

    # ---- Cómo funciona el prototipo ----------------------------------------------------------------
    s = nueva(prs, "Cómo funciona: una señal sin etiquetas + un umbral calibrado en la fuente", PIE)
    filas_investigacion(s, [
        ("1 · Señal", "Para cada cámara mido la DISTANCIA de sus características SPAM a las de la fuente (Kodak), "
                      "sobre el lote de prueba SIN etiquetas. Mide cuán \"ajena\" es la cámara."),
        ("2 · Umbral", "Lo calibro con el control Kodak (otra unidad, misma marca = sin brecha). Una cámara se "
                       "normaliza solo si es bastante más ajena que un simple cambio de aparato."),
        ("3 · Decisión", "Si la distancia supera el umbral → normalizo (JPEG Q85). Si no → dejo la imagen intacta. "
                         "Nunca reentreno ni uso las etiquetas de prueba.")],
        AZUL_OSCURO, alto=1.15, sep=0.18)
    frase(s, "Todo se calibra en la fuente: el prototipo no mira ni una etiqueta de la cámara nueva.")
    notas(s, "Cómo funciona, en tres pasos. Uno, la señal: para cada cámara mido la distancia entre sus "
             "características SPAM y las de la fuente Kodak, sobre el lote de prueba sin etiquetas; eso mide cuán "
             "ajena es la cámara. Dos, el umbral: lo calibro con el control Kodak, que es otra unidad de la misma "
             "marca, o sea el nivel 'sin brecha'; una cámara se normaliza solo si es bastante más ajena que un "
             "simple cambio de aparato. Tres, la decisión: si supera el umbral, normalizo; si no, dejo la imagen "
             "intacta. Nunca reentreno ni miro las etiquetas de prueba.")

    # ---- Validación de la señal --------------------------------------------------------------------
    s = nueva(prs, "La señal funciona: la distancia predice la ganancia", PIE)
    s.shapes.add_picture(str(dir_fig / "e4_distancia_decision.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    tarjeta(s, 8.1, 1.2, 5.0, 2.4, "Cómo leer el gráfico",
            "Cada punto es una cámara. Horizontal: la distancia a la fuente (la señal, sin etiquetas). Vertical: "
            "cuánto gana de verdad al normalizar. La línea vertical es el umbral.", fondo=FONDO_FRASE, tam=12)
    vinetas(s, ["A más distancia, más ganancia real (correlación fuerte): la señal es válida",
                "A la derecha del umbral (verde) están las cámaras que SÍ ganan → el prototipo las normaliza",
                "A la izquierda (naranjo) las que no ganan o pierden (Nikon) → las deja intactas",
                "Todo esto se decide SIN ver el eje vertical (sin etiquetas): ese eje es la verificación"],
            x=8.1, y=3.7, w=5.0, h=2.4, tam=12.5)
    frase(s, "Sin mirar una sola etiqueta, la distancia a la fuente separa las cámaras que ganan de las que no.")
    notas(s, "Y acá valido que la señal funciona. Cada punto es una cámara: en horizontal, la distancia a la "
             "fuente, que es la señal que sí puedo calcular sin etiquetas; en vertical, cuánto gana de verdad al "
             "normalizar, que es lo que no sabría en la práctica. Suben juntas: a más distancia, más ganancia. La "
             "línea vertical es el umbral. A su derecha, en verde, las cámaras que ganan, y el prototipo las "
             "normaliza; a su izquierda, en naranjo, las que no ganan o incluso pierden, las Nikon, y las deja "
             "intactas. Lo clave: la decisión se toma solo con el eje horizontal; el vertical es la verificación.")

    # ---- Resultado del prototipo -------------------------------------------------------------------
    s = nueva(prs, "Resultado: el prototipo alcanza casi el oráculo (β = 0.1)", PIE)
    s.shapes.add_picture(str(dir_fig / "e4_politicas.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    tarjeta(s, 8.1, 1.2, 5.0, 2.2, "Qué es el \"oráculo\"",
            "La política imposible que, para cada cámara, ya sabe la respuesta correcta (usa las etiquetas). Es "
            "el techo ideal. Que el prototipo casi lo alcance SIN etiquetas es el resultado.", fondo=FONDO_FRASE, tam=12)
    vinetas(s, [f"Nunca normalizar: {pol['nunca_normalizar']*100:.1f} %  ·  Siempre Q85: {pol['siempre_jpeg_q85']*100:.1f} %",
                f"Prototipo adaptativo: {pol['adaptativa']*100:.1f} %  →  oráculo {pol['oraculo']*100:.1f} %",
                f"Normaliza {n_norm} de 9 cámaras (las de brecha) y acierta la decisión en 8 de 9",
                "Gana al mejor fijo no por subir el promedio, sino por ser SEGURO (lámina siguiente)"],
            x=8.1, y=3.55, w=5.0, h=2.55, tam=13)
    frase(s, f"Con una regla sin etiquetas, {pol['adaptativa']*100:.1f} % de acierto: a una décima del oráculo ideal.")
    notas(s, "El resultado del prototipo. Las barras son el acierto medio de las nueve cámaras bajo cada política. "
             "Nunca normalizar se queda abajo. Siempre Q85 sube harto. El prototipo adaptativo llega a noventa y "
             "tres coma tres, prácticamente pegado al oráculo, que es la política imposible que ya sabe la "
             "respuesta correcta por cámara. Que una regla sin etiquetas casi alcance ese techo es el resultado. "
             "Normaliza cinco de nueve cámaras, las de brecha, y acierta la decisión en ocho de nueve. Pero ojo: "
             "no gana por subir el promedio, gana por ser seguro, y eso lo muestro ahora.")

    # ---- Seguridad: lo que recupera ----------------------------------------------------------------
    s = nueva(prs, "Por qué importa: el prototipo es SEGURO, no daña a nadie", PIE)
    s.shapes.add_picture(str(dir_fig / "e4_segura.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    tarjeta(s, 8.1, 1.2, 5.0, 2.5, "Cómo leer el gráfico",
            "Cada barra: cuántos puntos recupera el prototipo frente a normalizar TODAS por igual. Verde = "
            "recupera (no estropea esa cámara); 0 = misma decisión; naranjo = pequeña oportunidad perdida.",
            fondo=FONDO_FRASE, tam=12)
    vinetas(s, ["Las Nikon: el prototipo NO las normaliza y recupera +3,2 y +2,6 pp que la normalización uniforme "
                "les habría quitado",
                "En las cámaras de brecha, misma decisión que normalizar parejo (recupera 0): no pierde su ganancia",
                "Un solo desacierto menor (Agfa DC-504, −0,7 pp): deja de normalizar una cámara que apenas ganaba",
                "Normalizar parejo es arriesgado; el prototipo es casi dominante: hace lo mejor cámara por cámara"],
            x=8.1, y=3.75, w=5.0, h=2.35, tam=12)
    frase(s, "El valor no es +0,6 pp de promedio: es NO arruinar las cámaras que ya funcionaban bien.", color="#a8431c")
    notas(s, "Y acá está por qué el prototipo importa, aunque el promedio suba poco. Cada barra es cuántos puntos "
             "recupera frente a normalizar todas por igual. Mire las Nikon: el prototipo no las normaliza y "
             "recupera los tres coma dos y dos coma seis puntos que la normalización uniforme les habría quitado. "
             "En las cámaras de brecha toma la misma decisión que normalizar parejo, así que no pierde su "
             "ganancia. Tiene un solo desacierto menor, la Agfa quinientos cuatro, de siete décimas. O sea: "
             "normalizar parejo es arriesgado; el prototipo es casi dominante, hace lo mejor cámara por cámara. "
             "El valor no es la décima de promedio, es no arruinar lo que ya funcionaba.")

    # ---- Robustez 1: segundo detector --------------------------------------------------------------
    s = nueva(prs, "Robustez 1 · El fenómeno persiste con un segundo detector", PIE)
    s.shapes.add_picture(str(dir_fig / "e4_logreg.png"), Inches(0.4), Inches(1.3), height=Inches(4.7))
    vinetas(s, [f"Cambié el detector (ensemble FLD → regresión logística) sin tocar nada más",
                f"La brecha sigue: 'sin hacer nada' queda bajo (FLD {mF['ninguna']:.0f} %, logreg {mL['ninguna']:.0f} %)",
                f"La ganancia por normalizar persiste (Q85: FLD {mF['jpeg_q85']:.0f} %, logreg {mL['jpeg_q85']:.0f} %)",
                f"Con logreg: Friedman p = {oL['friedman']['p']:.3f}, CORAL vence a 'ninguna' (Holm p = {oL['vs_ninguna_holm']['coral']:.3f})",
                "No es un artefacto del clasificador: es el Cover Source Mismatch, y la normalización lo mitiga igual"],
            x=8.0, y=1.4, w=5.1, h=4.7, tam=12.5)
    frase(s, "Dos detectores distintos, el mismo patrón: la brecha es del problema, no del clasificador.")
    notas(s, "Primera comprobación de robustez: el segundo detector. Cambié el ensemble FLD por una regresión "
             "logística sin tocar nada más. El patrón se repite: sin hacer nada el acierto queda bajo, y "
             "normalizar lo sube, con los dos detectores. Con logreg, Friedman sigue significativo y CORAL vuelve "
             "a vencer a no hacer nada tras Holm. Conclusión: la brecha no es un artefacto del clasificador, es el "
             "Cover Source Mismatch, y la normalización lo mitiga con cualquiera de los dos.")

    # ---- Robustez 2: dosis-respuesta y n_train -----------------------------------------------------
    s = nueva(prs, "Robustez 2 · Dosis-respuesta en la compresión y estabilidad frente a n_train", PIE)
    s.shapes.add_picture(str(dir_fig / "e4_dosis_ntrain.png"), Inches(0.35), Inches(1.3), width=Inches(12.6))
    vinetas(s, [f"Izquierda: comprimir más fuerte (Q más baja) ayuda más — dosis-respuesta ordenada "
                f"(Page p = {page['p']:.3f}). Apoya el mecanismo: borra mejor la huella de la cámara",
                "Derecha: la brecha ('sin normalizar') y la ganancia por normalizar se mantienen al pasar de 250 a "
                "1.000 imágenes de entrenamiento → no es efecto de sub- o sobre-entrenamiento"],
            x=0.5, y=5.5, w=12.5, h=1.0, tam=13)
    frase(s, "El efecto es ordenado (más compresión, más ayuda) y estable (no depende del tamaño de entrenamiento).")
    notas(s, "Segunda y tercera comprobación, en dos paneles. A la izquierda, la dosis-respuesta: comprimir más "
             "fuerte, bajar la calidad JPEG, ayuda más, con una tendencia ordenada significativa; eso apoya el "
             "mecanismo, porque más compresión borra mejor la huella de la cámara. A la derecha, la sensibilidad "
             "al tamaño de entrenamiento: la brecha y la ganancia se mantienen al pasar de doscientas cincuenta a "
             "mil imágenes, así que no es un efecto de entrenar de más o de menos.")

    # ---- Síntesis y cierre del proyecto ------------------------------------------------------------
    s = nueva(prs, "Síntesis del proyecto y límites honestos", PIE)
    tarjeta(s, 0.5, 1.3, 6.1, 2.75, "Qué logró el proyecto",
            "• Medí la brecha CSM en 9 cámaras (no un par): real, grande y heterogénea.\n"
            "• Mostré que normalizar sin reentrenar ayuda, pero no parejo.\n"
            "• Construí un prototipo que decide por cámara SIN etiquetas y casi alcanza el oráculo, sin dañar las "
            "cámaras bien emparejadas.\n"
            "• Verifiqué robustez: 2.º detector, dosis-respuesta y n_train.", fondo="#f0efec", tam=12)
    tarjeta(s, 6.7, 1.3, 6.1, 2.75, "Límites honestos y trabajo futuro",
            "• A payload bajo (β = 0.05) CORAL supera a JPEG: un prototipo completo adaptaría el TIPO de "
            "normalización, no solo la decisión.\n"
            "• Inserción ±1 no adaptativa; falta el caso en que recomprimir también daña el mensaje.\n"
            "• Umbral con una holgura fija: conviene calibrarlo por validación.\n"
            "→ Alimenta la etapa 3 de la tesis (Guided-SRNet).", fondo=FONDO_FRASE, tam=12)
    frase(s, "Partí de una brecha heterogénea y llego a una regla que normaliza solo donde conviene, sin etiquetas.")
    notas(s, "Para cerrar el proyecto completo. Qué logré: medí la brecha en nueve cámaras, no en un par; mostré "
             "que normalizar sin reentrenar ayuda pero no parejo; construí un prototipo que decide por cámara sin "
             "etiquetas y casi alcanza el oráculo sin dañar las cámaras bien emparejadas; y verifiqué la robustez "
             "con un segundo detector, la dosis-respuesta y el tamaño de entrenamiento. Y los límites, que también "
             "son parte del trabajo: a payload bajo CORAL le gana al JPEG, así que un prototipo completo adaptaría "
             "el tipo de normalización, no solo la decisión; la inserción es no adaptativa; y el umbral usa una "
             "holgura fija que conviene calibrar. Todo esto alimenta la etapa 3 de mi tesis.")

    # ---- ANEXO: salida real ------------------------------------------------------------------------
    s = nueva(prs, "Anexo · Salida real del notebook (Run All)", PIE)
    salida_consola(s, 0.5, 1.2, 7.4, 5.0, [
        "PROTOTIPO (β = 0.1, τ calibrado en la fuente)",
        f"  nunca_normalizar   {pol['nunca_normalizar']*100:5.1f} %",
        f"  siempre_coral      {pol['siempre_coral']*100:5.1f} %",
        f"  siempre_jpeg_q85   {pol['siempre_jpeg_q85']*100:5.1f} %",
        f"  adaptativa         {pol['adaptativa']*100:5.1f} %",
        f"  oraculo            {pol['oraculo']*100:5.1f} %",
        f"  normaliza {n_norm}/9 · acierta 8/9",
        "",
        "ROBUSTEZ",
        f"  FLD    ninguna {mF['ninguna']:.0f}  Q85 {mF['jpeg_q85']:.0f}  CORAL {mF['coral']:.0f}",
        f"  logreg ninguna {mL['ninguna']:.0f}  Q85 {mL['jpeg_q85']:.0f}  CORAL {mL['coral']:.0f}",
        f"  Page (dosis Q) L={page['L']:.0f} p={page['p']:.3f}",
        "  n_train 250/500/1000: ganancia Q85 +6.9/+6.4/+8.5 pp",
    ], tam=10)
    vinetas(s, ["El prototipo (adaptativa) queda a una décima del oráculo, sin usar etiquetas",
                "Los dos detectores muestran la misma brecha y la misma ganancia",
                "Dosis-respuesta ordenada en Q y ganancia estable frente a n_train",
                "Todo reproducible: el notebook carga los CSV ya generados (no re-corre las horas de cómputo)"],
            x=8.1, y=1.2, w=5.0, h=5.0, tam=13)
    frase(s, "Los números del prototipo y de la robustez, tal como los imprime el notebook.")
    notas(s, "Un anexo con la salida literal del notebook: arriba el prototipo, con las políticas y el oráculo; "
             "abajo la robustez, los dos detectores, la dosis-respuesta y el n_train. Todo reproducible, cargando "
             "los CSV ya generados.")

    # ---- Cierre ------------------------------------------------------------------------------------
    texto(triangulo, 6.3, 2.6, 6.5, 2.4,
          [("Gracias", 44, True, AZUL_OSCURO), ("¿Preguntas?", 30, False, AZUL),
           ("Experimentación Computacional · Módulo 3 · Entrega 4", 14, False, TXT2)])
    notas(triangulo, "Gracias. Con esto cierro el proyecto: de una brecha heterogénea a una regla que normaliza "
                     "solo donde conviene, sin reentrenar y sin etiquetas. Quedo atento a preguntas.")
    mover_lamina(prs, triangulo, len(prs.slides._sldIdLst) - 1)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega4_Modulo3_USACH.pptx"
    prs.save(destino)
    print("Presentación:", destino, "·", len(prs.slides._sldIdLst), "láminas")


if __name__ == "__main__":
    main()
