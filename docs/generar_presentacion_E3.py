"""
Presentación de la Entrega 3 (corrida confirmatoria con potencia) con la PLANTILLA INSTITUCIONAL
USACH (16:9, variante A).

El entregable que se presenta es el notebook `notebooks/02_experimentos_hipotesis.ipynb`, ejecutado con
"Run All" sobre la corrida confirmatoria de 10 semillas (`results/metrics_summary.csv`, 1.800 evaluaciones).
Este deck es el apoyo visual: una lámina por idea, con el guion en las notas del orador
(ver docs/presentaciones/Guion_Presentacion_E3.md). Reutiliza los ayudantes del generador de la Entrega 1/2.

Titular honesto: con potencia, las hipótesis preregistradas NO alcanzan significancia tras Holm, pero el
efecto es real y grande en promedio; lo que lo esconde es la HETEROGENEIDAD entre cámaras (ayuda donde hay
brecha, estorba donde no la hay). Eso es un hallazgo falsable, no un fracaso: refina la pregunta hacia la
normalización según la fuente (etapa 3 de la tesis).

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E3.py results/metrics_summary.csv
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

# Reutiliza toda la maquinaria de la plantilla institucional (mismos imports probados en la Entrega 2).
import generar_presentacion_E1_usach as u  # noqa: E402
from generar_presentacion_E1_usach import (  # noqa: E402
    AZUL, AZUL_OSCURO, AQUA, NARANJA, FONDO_FRASE,
    GRIS, SUPERFICIE, TXT, TXT2, rgb,
    abrir_plantilla, nueva, caja_texto, tarjeta, frase, vinetas, tabla_pptx,
    texto, notas, filas_investigacion, flecha, mover_lamina)
from src.analisis import CONTROL, BETA_PRINCIPAL, por_camara, analizar  # noqa: E402

PIE = "Experimentación Computacional · Módulo 3 · Entrega 3"
REPO = "https://github.com/Pmiqueles-usach/exp-computacional-proyecto"
DATASET = "https://www.kaggle.com/datasets/micscodes/dresden-image-database"
BETA = BETA_PRINCIPAL  # 0.1
VERDE = "#2e8b57"  # ganancia (mejora)
COND_ORDEN = ["ninguna", "jpeg_q95", "jpeg_q85", "jpeg_q75", "jpeg_tabla_kodak", "coral"]
COND_NOMBRE = {"ninguna": "Sin hacer nada", "jpeg_q95": "JPEG Q95", "jpeg_q85": "JPEG Q85",
               "jpeg_q75": "JPEG Q75", "jpeg_tabla_kodak": "JPEG tabla Kodak", "coral": "CORAL"}


# ---------------------------------------------------------------- figuras (datos confirmatorios, 10 semillas)
def _tabla_beta(agg, beta):
    ext = agg[(agg.tasa_cambio == beta) & (agg.dominio != CONTROL)]
    return ext.pivot(index="dominio", columns="condicion", values="bacc")


def fig_delta_camaras(agg, dir_fig):
    """FIGURA CENTRAL: Δ(Q85 − ninguna) por cámara (β = 0.1). Verde = mejora, naranjo = empeora.
    Muestra por qué el efecto medio es grande pero el test sobre 9 cámaras no es significativo."""
    t = _tabla_beta(agg, BETA)
    d = ((t["jpeg_q85"] - t["ninguna"]) * 100).sort_values()
    colores = [VERDE if v > 0 else NARANJA for v in d]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    ax.barh(d.index, d.values, color=colores, height=0.62)
    for y, v in enumerate(d.values):
        ax.text(v + (0.5 if v >= 0 else -0.5), y, f"{v:+.1f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=10, color=TXT)
    ax.axvline(0, color=TXT2, lw=1.2)
    ax.set_xlim(-8, 46)
    ax.set_xlabel("Cambio en el acierto (BACC) al recomprimir a JPEG Q85, en puntos porcentuales (β = 0.1)")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.text(0.98, 0.04, f"{(d > 0).sum()} de 9 mejoran  ·  {(d < 0).sum()} empeoran",
            transform=ax.transAxes, ha="right", fontsize=11, color=AZUL_OSCURO, weight="bold")
    fig.tight_layout(); fig.savefig(dir_fig / "e3_delta_camaras.png", dpi=200); plt.close(fig)


def fig_condiciones(agg, dir_fig):
    """BACC media por condición (9 cámaras no vistas, β = 0.1). Resalta 'ninguna' y CORAL."""
    ext = agg[(agg.tasa_cambio == BETA) & (agg.dominio != CONTROL)]
    m = (ext.groupby("condicion").bacc.mean() * 100).reindex(COND_ORDEN)
    nombres = [COND_NOMBRE[c] for c in m.index]
    colores = [NARANJA if c == "ninguna" else (AZUL_OSCURO if c == "coral" else AZUL) for c in m.index]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    barras = ax.bar(nombres, m.values, color=colores, width=0.66)
    ax.axhline(m["ninguna"], color=NARANJA, lw=1, ls="--")
    for b, v in zip(barras, m.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.0f}", ha="center", fontsize=10, color=TXT)
    ax.text(5.3, m["coral"] + 1.6, "★ vence a\n'sin hacer nada'\n(Holm p=0.010)", ha="center",
            fontsize=8.5, color=AZUL_OSCURO)
    ax.set_ylim(78, 97); ax.set_ylabel("% de acierto medio (BACC), β = 0.1")
    ax.grid(axis="y", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right", fontsize=9)
    fig.tight_layout(); fig.savefig(dir_fig / "e3_condiciones.png", dpi=200); plt.close(fig)


def fig_brecha_ganancia(agg, dir_fig):
    """Dispersión: brecha inicial de cada cámara (control − ninguna) vs ganancia Q85. Motiva normalizar
    según la fuente. Se advierte en el guion que brecha y ganancia comparten BACC(ninguna)."""
    t = _tabla_beta(agg, BETA)
    ctrl = agg[(agg.tasa_cambio == BETA) & (agg.condicion == "ninguna") & (agg.dominio == CONTROL)].bacc.mean()
    brecha = (ctrl - t["ninguna"]) * 100
    ganancia = (t["jpeg_q85"] - t["ninguna"]) * 100
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    ax.axhline(0, color=TXT2, lw=1, ls="--")
    ax.scatter(brecha, ganancia, s=70, color=AZUL, edgecolor=SUPERFICIE, zorder=3)
    for cam in t.index:
        ax.annotate(cam.replace(" ", "\n", 1), (brecha[cam], ganancia[cam]),
                    textcoords="offset points", xytext=(6, 4), fontsize=7.5, color=TXT2)
    ax.set_xlabel("Brecha inicial de la cámara: cuánto pierde sin normalizar (pp vs. control Kodak)")
    ax.set_ylabel("Ganancia al normalizar\n(Q85 − ninguna, pp)")
    ax.grid(color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.text(0.03, 0.95, "ρ de Spearman = 0.97", transform=ax.transAxes, fontsize=11,
            color=AZUL_OSCURO, weight="bold", va="top")
    fig.tight_layout(); fig.savefig(dir_fig / "e3_brecha_ganancia.png", dpi=200); plt.close(fig)


def salida_consola(s, x, y, w, h, lineas, tam=10):
    """Caja estilo 'consola' con la salida textual VERBATIM del notebook."""
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.04
    r.fill.solid(); r.fill.fore_color.rgb = rgb("#13302d"); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.14); tf.margin_top = tf.margin_bottom = Inches(0.1)
    for i, ln in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = PP_ALIGN.LEFT
        p.font.size = Pt(tam); p.font.name = "DejaVu Sans Mono"
        p.font.color.rgb = rgb("#9fe7c9" if ln.strip().startswith(("H1", "H2", "H3", "holm", "brecha",
                                                                    "friedman", "coral", "ninguna")) else "#e4f7ef")
        p.space_after = Pt(1)
    return r


# ---------------------------------------------------------------- presentación
def main():
    csv = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "results" / "metrics_summary.csv")
    res = pd.read_csv(csv)
    dir_fig = RAIZ / "results" / "figures"; dir_fig.mkdir(parents=True, exist_ok=True)
    agg = por_camara(res)
    out = analizar(res)
    fig_delta_camaras(agg, dir_fig); fig_condiciones(agg, dir_fig); fig_brecha_ganancia(agg, dir_fig)

    br = out["brecha_csm"][BETA]
    h1, h2, h3, holm = out["H1"], out["H2"], out["H3"], out["holm"]
    fried, vsn = out["friedman"], out["vs_ninguna_holm"]
    sp = out["spearman_brecha_vs_ganancia"]
    ext = agg[(agg.tasa_cambio == BETA) & (agg.dominio != CONTROL)]
    bacc_cond = ext.groupby("condicion").bacc.mean() * 100
    t = _tabla_beta(agg, BETA)
    d85 = (t["jpeg_q85"] - t["ninguna"])
    n_suben, n_bajan = int((d85 > 0).sum()), int((d85 < 0).sum())
    delta_b = h3["delta_medio_por_beta"]

    prs, portada, triangulo = abrir_plantilla()

    # ---- Portada -----------------------------------------------------------------------------------
    texto(portada, 0.8, 3.6, 11.7, 1.9,
          [("Entrega 3 · Corrida confirmatoria con potencia", 20, True, "#ffe2bf"),
           ("El efecto de normalizar es real y grande en promedio,", 25, True, "#ffffff"),
           ("pero heterogéneo: ayuda donde hay brecha y estorba donde no la hay", 22, True, "#ffffff")],
          align=PP_ALIGN.CENTER)
    texto(portada, 0.8, 5.55, 11.7, 0.8,
          [("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis (Dresden)", 15, False, "#e2f3f1"),
           ("10 semillas · 1.800 evaluaciones · Experimentación Computacional · Módulo 3 · Diciembre 2026", 13, False, "#e2f3f1")],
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
          "Esta semana traigo la corrida confirmatoria, ya con potencia estadística: las 10 semillas nuevas "
          "que anuncié en el PoC, 1.800 evaluaciones en total. Adelanto el titular, porque es el corazón de la "
          "entrega y es un resultado honesto: con potencia, mis tres hipótesis preregistradas NO alcanzan "
          "significancia después de la corrección de Holm. Pero eso no es un fracaso, es el hallazgo. El efecto "
          "de normalizar es real y grande en promedio —más ocho puntos de acierto—; lo que impide que el test lo "
          "declare significativo es que es MUY heterogéneo entre cámaras: ayuda muchísimo donde hay brecha y "
          "estorba un poco donde no la hay. Esa heterogeneidad, que es falsable y la dejé preinscrita, es lo que "
          "refina mi pregunta hacia la normalización según la fuente, que es la etapa 3 de mi tesis.")

    # ---- En qué etapa estamos ----------------------------------------------------------------------
    s = nueva(prs, "¿En qué etapa estamos y qué cambia hoy?", PIE)
    etapas = [("Entrega 1 ✓", "Problema, pregunta,\nhipótesis y plan", "#8fb0ad"),
              ("Entrega 2 ✓", "PoC: todo corre\ncon datos reales\n(1 semilla, sin potencia)", "#8fb0ad"),
              ("Entrega 3 · HOY", "Corrida completa\ncon POTENCIA:\nprobar las hipótesis", NARANJA),
              ("Entrega 4", "Prototipo final\n+ robustez\n+ reporte", AQUA)]
    for i, (tit, txt, c) in enumerate(etapas):
        caja_texto(s, 0.5 + i * 3.12, 1.3, 2.92, 1.95, tit, txt, c, tam=13)
    tarjeta(s, 0.5, 3.55, 6.1, 2.55, "Qué cambia respecto del PoC",
            "El PoC (E2) usó 1 semilla: mostró que TODO corre, pero sin potencia para concluir.\n"
            "Hoy corro las 10 semillas confirmatorias (100–109, distintas del piloto): 1.800 evaluaciones. "
            "Ahora SÍ se pueden probar las hipótesis.", fondo="#f0efec", tam=14)
    tarjeta(s, 6.7, 3.55, 6.1, 2.55, "Las reglas estaban fijadas de antemano",
            "H1, H2 y H3, la unidad de análisis (la cámara, n = 9), las pruebas (Wilcoxon, TOST, Page) y la "
            "corrección de Holm se preinscribieron en la Entrega 1, ANTES de ver estos datos. Por eso el "
            "resultado —salga como salga— es creíble.", fondo=FONDO_FRASE, tam=13)
    frase(s, "Hoy no cambio el diseño para que dé bonito: lo fijé antes y reporto lo que salió.")
    notas(s, "Para ubicarnos. En la Entrega 1 presenté el problema y las hipótesis; en la 2, la prueba de "
             "concepto, que mostró que todo corre pero con una sola semilla, sin potencia. Hoy es la 3: la "
             "corrida completa con las 10 semillas confirmatorias, mil ochocientas evaluaciones, y ahora sí con "
             "potencia para probar las hipótesis. Dos cosas importantes. Primero, qué cambia respecto del PoC: "
             "pasé de una semilla a diez, de verificar el código a poder concluir. Segundo, y esto es clave para "
             "la credibilidad: las hipótesis, la unidad de análisis, las pruebas y la corrección de Holm las "
             "preinscribí en la Entrega 1, antes de ver estos datos. No ajusté nada después. Por eso el "
             "resultado, salga como salga, es creíble.")

    # ---- Recordatorio de hipótesis -----------------------------------------------------------------
    s = nueva(prs, "Las tres hipótesis preregistradas (recordatorio)", PIE)
    tabla_pptx(s, [["", "Lo que afirma", "Prueba"],
                   ["H1", "Con β = 0.1, recomprimir la portadora a JPEG Q85 AUMENTA el acierto frente a no "
                          "normalizar", "Wilcoxon pareado (unilateral)"],
                   ["H2", "La ganancia NO es específica de la fuente: la tabla JPEG de Kodak y una tabla "
                          "estándar (Q85) dan acierto equivalente (± 2 pp)", "TOST (equivalencia)"],
                   ["H3", "La ganancia de Q85 CRECE con el tamaño del mensaje (β = 0.05 < 0.1 < 0.4)",
                    "Tendencia de Page"]],
               0.5, 1.4, 12.3, anchos=[0.7, 8.6, 3.0], tam=13)
    tarjeta(s, 0.5, 4.5, 12.3, 1.6,
            "Unidad de análisis: la cámara (n = 9), no la foto",
            "Promedio la métrica de cada cámara sobre las 10 semillas y comparo las 9 cámaras no vistas. Las "
            "semillas dentro de una misma cámara no son independientes; usar fotos sueltas inflaría la muestra. "
            "Corrijo por hacer 3 pruebas a la vez con Holm (α = 0.05).", fondo=FONDO_FRASE, tam=13)
    frase(s, "Tres afirmaciones falsables, fijadas antes de los datos. Ahora las enfrento a la corrida con potencia.")
    notas(s, "Un recordatorio rápido de las tres hipótesis. H1: con un mensaje mediano, recomprimir la foto a "
             "JPEG Q85 aumenta el acierto frente a no hacer nada; se prueba con Wilcoxon. H2: esa ganancia no es "
             "específica de la cámara fuente, o sea, la tabla de compresión de la Kodak y una estándar dan lo "
             "mismo; se prueba con TOST, que es una prueba de equivalencia. H3: la ganancia crece con el tamaño "
             "del mensaje; se prueba con la tendencia de Page. Y la unidad de análisis es la cámara, no la foto: "
             "promedio cada cámara sobre las diez semillas y comparo las nueve cámaras no vistas, corrigiendo por "
             "hacer tres pruebas con Holm.")

    # ---- La corrida --------------------------------------------------------------------------------
    s = nueva(prs, "La corrida confirmatoria (Celdas 1–3 del notebook)", PIE)
    tabla_pptx(s, [["Factor", "Niveles"],
                   ["Semillas nuevas", "10 (100–109), distintas de las del piloto"],
                   ["Tamaño del mensaje (β)", "0.4,  0.1,  0.05"],
                   ["Qué le hago a la foto", "sin hacer nada · JPEG Q95/Q85/Q75 · tabla Kodak · CORAL"],
                   ["Cámaras", "9 no vistas + control Kodak (otra unidad)"],
                   ["Total", "10 × 3 × 6 × 10 = 1.800 evaluaciones"]],
               0.5, 1.35, 7.6, anchos=[3.0, 4.6], tam=13)
    caja_texto(s, 8.4, 1.35, 4.5, 2.2, "Costo real de esta corrida",
               "630 s ≈ 10,5 min en equipo local.\n(≈ 3 h en Colab gratis).\nUna sola vez → viable.", AQUA, tam=14)
    tarjeta(s, 8.4, 3.75, 4.5, 2.35, "Reproducible",
            "El notebook clona el repo, descarga el dataset público y carga el CSV ya generado para no esperar "
            "la corrida completa en Colab. El código que la produjo queda a la vista.", fondo="#f0efec", tam=13)
    frase(s, "Mismo pipeline del PoC, ahora con 10 semillas: 1.800 evaluaciones en ~10 minutos.")
    notas(s, "La corrida es el mismo pipeline del PoC, pero completo: diez semillas nuevas, las cien a ciento "
             "nueve, distintas de las del piloto para no contaminar; tres tamaños de mensaje; seis formas de "
             "tratar la foto; nueve cámaras no vistas más el control. Mil ochocientas evaluaciones. Costó 630 "
             "segundos, unos diez minutos y medio en mi equipo, o unas tres horas en Colab gratis; como es una "
             "sola vez, es perfectamente viable. El notebook queda reproducible: clona el repo, baja el dataset "
             "público y carga el CSV ya generado, para que quien lo evalúe no tenga que esperar las tres horas.")

    # ---- Resultado confirmatorio H1-H3 -------------------------------------------------------------
    s = nueva(prs, "Resultado confirmatorio: H1–H3 con potencia (Celda 4)", PIE)
    tabla_pptx(s, [["", "Resultado (10 semillas, n = 9 cámaras)", "p (Holm)", "¿Se confirma?"],
                   ["H1", f"mejora media +{h1['media_delta']*100:.1f} pp (mediana +{h1['mediana_delta']*100:.1f}); "
                          f"IC95 [{h1['ic95_boot_delta'][0]*100:+.1f}, {h1['ic95_boot_delta'][1]*100:+.1f}] pp; "
                          f"Wilcoxon p = {h1['p']:.3f}", f"{holm['H1']:.3f}", "No (Holm)"],
                   ["H2", f"tabla Kodak − Q85 = {h2['media_delta']*100:+.1f} pp; TOST p = {h2['p']:.3f}",
                    f"{holm['H2']:.3f}", "No concluyente"],
                   ["H3", f"Page L = {h3['L']:.0f}, p = {h3['p']:.3f}; Δ por β: "
                          f"{delta_b[0.05]*100:.1f} → {delta_b[0.1]*100:.1f} → {delta_b[0.4]*100:.1f} pp "
                          f"(no monótona: baja en β=0.4)", f"{holm['H3']:.3f}", "No (Holm)"]],
               0.5, 1.3, 12.3, anchos=[0.6, 8.1, 1.3, 2.3], tam=12)
    tarjeta(s, 0.5, 4.35, 12.3, 1.85,
            "Lo honesto primero, y por qué NO es un fracaso",
            "Ninguna de las tres hipótesis preregistradas alcanza significancia tras Holm. Pero H1 tiene un efecto "
            "medio claro (+8 pp, con intervalo de confianza que NO incluye el cero) y un tamaño de efecto grande "
            "(r = 0.56): la señal existe. Lo que impide la significancia es la heterogeneidad entre cámaras "
            "(lámina siguiente). H3 además revela algo útil: la ganancia no crece sin parar, baja con mensajes "
            "grandes porque 'sin hacer nada' ya acierta casi todo (efecto techo).",
            fondo=FONDO_FRASE, tam=12)
    frase(s, "Reporto lo que salió: el test preregistrado no confirma H1–H3. El porqué es el verdadero resultado.",
          color="#a8431c")
    notas(s, "Y acá está el resultado confirmatorio, lo digo tal cual salió. Ninguna de las tres hipótesis, con la "
             "corrección de Holm, llega a significancia. H1: recomprimir a Q85 da una mejora media de ocho puntos, "
             "con un intervalo de confianza que no incluye el cero y un tamaño de efecto grande, r igual a cero "
             "coma cinco seis; pero el Wilcoxon da p de cero coma cero ocho, que con Holm queda en cero coma "
             "veinticinco. H2, la equivalencia, no concluyente. H3, la tendencia de Page, p de cero coma diez, "
             "tampoco significativa, y de hecho la ganancia no es monótona: sube con mensaje mediano y baja con "
             "mensaje grande, porque ahí 'no hacer nada' ya acierta casi todo y no queda techo para mejorar. "
             "Entonces, ¿por qué no es un fracaso? Porque la señal de H1 existe, es grande en promedio; lo que la "
             "esconde es que el efecto es heterogéneo entre cámaras, y eso lo muestro en la lámina que sigue.")

    # ---- LA EXPLICACIÓN: heterogeneidad ------------------------------------------------------------
    s = nueva(prs, "Por qué el test no es significativo: la heterogeneidad (β = 0.1)", PIE)
    s.shapes.add_picture(str(dir_fig / "e3_delta_camaras.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    tarjeta(s, 8.1, 1.2, 5.0, 2.35,
            "Cómo leer el gráfico",
            "Cada barra es una cámara. Verde = recomprimir a Q85 SUBE el acierto; naranjo = lo BAJA. "
            "El largo = cuántos puntos porcentuales cambia.", fondo=FONDO_FRASE, tam=12)
    vinetas(s, [f"Donde hay brecha, la ganancia es enorme: Canon +{d85.get('Canon Ixus55', 0)*100:.0f} pp, "
                f"Pentax +{d85.get('Pentax W60', 0)*100:.0f}, Agfa DC-733s +{d85.get('Agfa DC-733s', 0)*100:.0f}",
                f"Donde no hay brecha, estorba un poco: las dos Nikon pierden 2–3 pp",
                f"{n_suben} de 9 cámaras mejoran, {n_bajan} empeoran → el Wilcoxon sobre 9 cámaras no alcanza p < 0.05, "
                "aunque el promedio suba claramente",
                "Conclusión: normalizar PAREJO no es la respuesta. Hay que normalizar SEGÚN la cámara"],
            x=8.1, y=3.65, w=5.0, h=2.5, tam=13)
    frase(s, "El promedio sube +8 pp, pero 3 cámaras caen: por eso el test es exigente y por eso conviene decidir por cámara.",
          color="#a8431c", tam=15)
    notas(s, "Esta es la lámina que explica todo. Cada barra es una cámara: verde si recomprimir a Q85 le sube el "
             "acierto, naranjo si se lo baja. Mire el contraste: donde la cámara tenía brecha, la ganancia es "
             "enorme —Canon más cuarenta puntos, Pentax y Agfa más quince—; pero donde la cámara ya andaba bien, "
             "las dos Nikon, normalizar les quita dos o tres puntos. Seis de nueve mejoran, tres empeoran. El "
             "Wilcoxon trabaja con las nueve cámaras y, con tres que van en contra, no llega a significancia, aunque "
             "el promedio suba clarísimo. Y esa es justamente la conclusión valiosa: normalizar a todas por igual "
             "no es la respuesta; hay que normalizar según la cámara. Eso conecta directo con la etapa 3 de mi tesis.")

    # ---- Exploratorio con más potencia -------------------------------------------------------------
    s = nueva(prs, "Con más potencia (todas las fotos): la normalización SÍ ayuda", PIE)
    s.shapes.add_picture(str(dir_fig / "e3_condiciones.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    vinetas(s, [f"Friedman (¿difieren las 6 formas de tratar la foto?): χ² = {fried['chi2']:.1f}, "
                f"p = {fried['p']:.3f} → SÍ difieren",
                f"CORAL vence a 'sin hacer nada' incluso con Holm (p = {vsn['coral']:.3f}): es la única que lo logra "
                "en el test por cámara, porque ayuda de forma más pareja",
                f"Modelo mixto (540 observaciones, cámara como efecto aleatorio): 'sin hacer nada' queda ~6 pp por "
                "debajo de CORAL (p < 0.001). Con más datos, la ventaja de normalizar se confirma",
                "JPEG Q85/Q75 dan el mayor acierto MEDIO (~93 %), pero no pasan el test por cámara por culpa de las "
                "Nikon; CORAL es más estable"],
            x=8.0, y=1.2, w=5.1, h=5.0, tam=12.5)
    frase(s, "Cuando uso toda la información (no solo 9 medias), la ventaja de normalizar aparece clara: CORAL y JPEG ≫ no hacer nada.")
    notas(s, "El análisis preregistrado es deliberadamente exigente: resume cada cámara en un número y compara "
             "nueve. Pero tengo análisis exploratorios con más potencia, y cuentan una historia coherente. "
             "Friedman confirma que las seis formas de tratar la foto difieren, con p de cero coma cero uno. CORAL "
             "es la única condición que vence a 'no hacer nada' incluso después de Holm, con p de cero coma cero "
             "uno, porque ayuda de forma más pareja entre cámaras. Y el modelo mixto, que usa las quinientas "
             "cuarenta observaciones con la cámara como efecto aleatorio, deja a 'no hacer nada' seis puntos por "
             "debajo de CORAL con p menor a cero coma cero cero uno. O sea: cuando uso toda la información, no solo "
             "nueve promedios, la ventaja de normalizar se confirma. El JPEG da el mayor acierto medio, pero CORAL "
             "es el más estable y el que pasa el test exigente.")

    # ---- Brecha vs ganancia ------------------------------------------------------------------------
    s = nueva(prs, "La pista para la Entrega 4: normalizar según la fuente", PIE)
    s.shapes.add_picture(str(dir_fig / "e3_brecha_ganancia.png"), Inches(0.4), Inches(1.2), height=Inches(4.9))
    tarjeta(s, 8.1, 1.2, 5.0, 2.5,
            "Cómo leer el gráfico",
            "Cada punto es una cámara. Eje horizontal: cuánto pierde esa cámara sin normalizar (su 'brecha'). "
            "Eje vertical: cuánto gana al recomprimir a Q85. Suben juntos: a más brecha, más ganancia.",
            fondo=FONDO_FRASE, tam=12)
    vinetas(s, [f"Correlación fortísima: ρ = {sp['rho']:.2f} (p < 0.001)",
                "Las cámaras con mucha brecha (Canon, Pentax, Agfa-733s) son las que más ganan al normalizar",
                "Las que casi no tienen brecha (Nikon) pierden un poco → por eso conviene NO tocarlas",
                "Advertencia honesta: brecha y ganancia comparten el término 'sin normalizar', así que parte de la "
                "correlación es acoplamiento matemático. Por eso lo reporto como exploratorio, no como prueba"],
            x=8.1, y=3.85, w=5.0, h=2.3, tam=12.5)
    frase(s, "Si supiera de antemano qué cámaras tienen brecha, normalizaría solo esas: esa es la etapa 3 de mi tesis.")
    notas(s, "Esta última figura de resultados es la pista para la Entrega 4 y el puente con mi tesis. Cada punto "
             "es una cámara. En el eje horizontal, cuánto pierde esa cámara sin normalizar, su brecha. En el "
             "vertical, cuánto gana al recomprimir. Suben juntos, con una correlación de cero coma noventa y siete: "
             "las cámaras con más brecha son las que más ganan, y las que casi no tienen brecha, las Nikon, pierden "
             "un poco. Debo ser honesto: la brecha y la ganancia comparten el término 'sin normalizar', así que "
             "parte de esa correlación es acoplamiento matemático; por eso lo reporto como exploratorio. Pero la "
             "idea de fondo es sólida y es justo la etapa 3 de mi tesis: si pudiera estimar qué cámaras tienen "
             "brecha, normalizaría solo esas, en vez de parejo a todas.")

    # ---- Qué aprendimos / plan ---------------------------------------------------------------------
    s = nueva(prs, "Qué concluyo y qué viene (Entrega 4)", PIE)
    tarjeta(s, 0.5, 1.3, 6.1, 2.5, "Lo que esta corrida deja probado",
            "1 · La brecha CSM es real, grande y heterogénea (control Kodak "
            f"{br['control']*100:.0f} % vs. no vistas {br['no_vistas_media']*100:.0f} %).\n"
            "2 · Normalizar ayuda EN PROMEDIO (+8 pp), pero no parejo: las hipótesis simples no se confirman.\n"
            "3 · La ganancia se concentra donde hay brecha (ρ = 0.97).", fondo="#f0efec", tam=13)
    tarjeta(s, 6.7, 1.3, 6.1, 2.5, "Entrega 4 · 15 dic",
            "• Normalización SEGÚN la fuente (decidir por cámara), no parejo.\n"
            "• Robustez con un 2.º detector (regresión logística).\n"
            "• Caso en que recomprimir también daña el mensaje.\n"
            "• Sensibilidad a n_train y a la calidad Q. Reporte final.", fondo=AQUA, col_tit="#ffffff",
            col_txt="#ffffff", tam=13)
    frase(s, "Las hipótesis simples se refinan, no se abandonan: el dato dice 'normaliza, pero según la cámara'.")
    notas(s, "Para cerrar, qué concluyo. Uno: la brecha por cambiar de cámara es real, grande y muy desigual. Dos: "
             "normalizar ayuda en promedio, más de ocho puntos, pero no de forma pareja, y por eso las hipótesis "
             "simples, tal como las escribí, no se confirman con el test exigente. Tres: la ganancia se concentra "
             "donde hay brecha. ¿Qué viene en la Entrega 4? Lo que este resultado me pide: normalización según la "
             "fuente, decidir cámara por cámara en vez de parejo; robustez con un segundo detector; el caso en que "
             "recomprimir también daña el mensaje; y la sensibilidad al tamaño de entrenamiento y a la calidad. Las "
             "hipótesis no se abandonan: se refinan. El dato dice 'normaliza, pero según la cámara'.")

    # ---- ANEXO: salida real del notebook -----------------------------------------------------------
    s = nueva(prs, "Anexo · La salida real del notebook (Run All, 7 dic 2026)", PIE)
    salida_consola(s, 0.5, 1.2, 7.3, 5.0, [
        "brecha_csm (β = 0.1)",
        f" control {br['control']:.3f} | no_vistas {br['no_vistas_media']:.3f} | min {br['no_vistas_min']:.3f}",
        "",
        f"H1  mediana +{h1['mediana_delta']*100:.1f} pp  media +{h1['media_delta']*100:.1f} pp",
        f"    Wilcoxon W={h1['W']:.0f}  p={h1['p']:.3f}  r={h1['r_biserial']:.2f}",
        f"    IC95 boot [{h1['ic95_boot_delta'][0]*100:+.1f}, {h1['ic95_boot_delta'][1]*100:+.1f}] pp",
        f"H2  media_delta {h2['media_delta']*100:+.1f} pp  TOST p={h2['p']:.3f}",
        f"H3  Page L={h3['L']:.0f}  p={h3['p']:.3f}",
        f"holm  H1 {holm['H1']:.3f} | H2 {holm['H2']:.3f} | H3 {holm['H3']:.3f}",
        "",
        f"friedman chi2={fried['chi2']:.1f}  p={fried['p']:.3f}",
        f"coral vs ninguna (Holm) p={vsn['coral']:.3f}",
        f"spearman brecha-ganancia rho={sp['rho']:.2f}",
    ], tam=11)
    vinetas(s, ["brecha_csm: el control Kodak casi no pierde; las 9 no vistas caen y alguna llega al azar (0.50)",
                "H1: efecto medio grande (+8 pp, IC sin el 0, r=0.56), pero p=0.08 → Holm no lo confirma",
                "H2 no concluyente; H3 no significativa y no monótona (efecto techo en β=0.4)",
                "holm: los tres p corregidos, todos > 0.05",
                "Exploratorio con potencia: Friedman significativo, CORAL vence a 'ninguna', ρ brecha-ganancia = 0.97"],
            x=8.0, y=1.2, w=5.1, h=5.0, tam=12.5)
    frase(s, "Todo el aparato estadístico corre y los números están a la vista: la lectura honesta es la de este deck.")
    notas(s, "Dejo un anexo con la salida literal del notebook para seguir la ejecución y responder preguntas. "
             "Arriba la brecha, luego las tres hipótesis con sus efectos e intervalos, los p corregidos por Holm, "
             "y abajo el exploratorio: Friedman, CORAL contra no hacer nada, y la correlación brecha-ganancia.")

    # ---- Cierre ------------------------------------------------------------------------------------
    texto(triangulo, 6.3, 2.6, 6.5, 2.4,
          [("Gracias", 44, True, AZUL_OSCURO), ("¿Preguntas?", 30, False, AZUL),
           ("Experimentación Computacional · Módulo 3 · Entrega 3", 14, False, TXT2)])
    notas(triangulo, "Gracias, quedo atento a preguntas. Si quieren, muestro el notebook corriendo en vivo.")
    mover_lamina(prs, triangulo, len(prs.slides._sldIdLst) - 1)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega3_Modulo3_USACH.pptx"
    prs.save(destino)
    print("Presentación:", destino, "·", len(prs.slides._sldIdLst), "láminas")


if __name__ == "__main__":
    main()
