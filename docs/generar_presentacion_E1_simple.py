"""
Genera una versión DIVULGATIVA de la presentación de la Entrega 1, pensada para compañeros que no
trabajan con imágenes. Usa analogías, figuras sencillas y deja el guion en las notas del orador.

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E1_simple.py results/piloto_3semillas.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))
from generar_presentacion_E1 import (AQUA, AZUL, GRIS, NARANJA, SUPERFICIE, TXT, TXT2,  # noqa: E402
                                     caja, nueva, rgb, tabla_pptx, vinetas)
from src.analisis import CONTROL, analizar, por_camara  # noqa: E402
from src.data_loader import leer_gris  # noqa: E402
from src.transformaciones import insertar_pm1  # noqa: E402

PIE = "Experimentación Computacional · Módulo 3 · Entrega 1"
AZUL_OSCURO = "#184f95"


# ---------------------------------------------------------------- figuras
def fig_foto_secreta(dir_fig):
    """Foto real de Kodak: original, con mensaje oculto y diferencia aumentada."""
    ruta = sorted((RAIZ / "data" / "raw" / "Cover").glob("*Kodak_M1063_0_*.png"))[5]
    cover = leer_gris(ruta)
    stego = insertar_pm1(cover, 0.4, np.random.default_rng(0))
    dif = stego.astype(int) - cover.astype(int)
    fig, axs = plt.subplots(1, 3, figsize=(10, 4.0))
    for ax, img, tit, cmap, lim in [(axs[0], cover, "Foto original", "gray", (0, 255)),
                                    (axs[1], stego, "Foto con mensaje oculto", "gray", (0, 255)),
                                    (axs[2], dif, "Diferencia (aumentada)\nsólo ±1 de brillo en 0–255", "RdBu", (-1, 1))]:
        ax.imshow(img, cmap=cmap, vmin=lim[0], vmax=lim[1], interpolation="nearest")
        ax.set_title(tit, fontsize=11, color=TXT, pad=8); ax.axis("off")
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(dir_fig / "e1s_foto_secreta.png", dpi=200); plt.close(fig)


def fig_camaras(dir_fig):
    """Una foto de ejemplo de 5 cámaras distintas del subconjunto Dresden."""
    dir_c = RAIZ / "data" / "raw" / "Cover"
    camaras = [("Kodak_M1063", "Kodak M1063"), ("Canon_Ixus55", "Canon Ixus55"), ("Nikon_D70_", "Nikon D70"),
               ("FinePixJ50", "Fujifilm J50"), ("Pentax_OptioW60", "Pentax W60")]
    fig, axs = plt.subplots(1, len(camaras), figsize=(10, 2.6))
    for ax, (clave, nombre) in zip(axs, camaras):
        rutas = sorted(dir_c.glob(f"*{clave}*.png"))
        ax.imshow(leer_gris(rutas[len(rutas) // 3]), cmap="gray", vmin=0, vmax=255)
        ax.set_title(nombre, fontsize=10, color=TXT); ax.axis("off")
    fig.tight_layout(); fig.savefig(dir_fig / "e1s_camaras.png", dpi=200); plt.close(fig)


def fig_brecha_simple(agg, dir_fig):
    """Porcentaje de acierto por cámara sin hacer nada (β = 0.1), con la línea del azar."""
    b = agg[(agg.tasa_cambio == 0.1) & (agg.condicion == "ninguna")].sort_values("bacc")
    etiq = [("Kodak (otra unidad, misma marca)" if d == CONTROL else d) for d in b.dominio]
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    colores = [AQUA if d == CONTROL else (NARANJA if v < 0.8 else AZUL) for d, v in zip(b.dominio, b.bacc)]
    ax.barh(etiq, b.bacc * 100, color=colores, height=0.62)
    for y, v in enumerate(b.bacc * 100):
        ax.text(v + 0.8, y, f"{v:.0f} %", va="center", fontsize=10, color=TXT)
    ax.axvline(50, color=TXT2, lw=1.2, ls="--")
    ax.text(50.8, len(b) - 0.45, "50 % = lanzar una moneda", fontsize=9, color=TXT2)
    ax.set_xlim(40, 108); ax.set_xlabel("% de acierto del detector (entrenado sólo con Kodak)")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(dir_fig / "e1s_brecha_simple.png", dpi=200); plt.close(fig)


def fig_antes_despues(agg, dir_fig):
    """Antes (sin normalizar) y después (JPEG Q85) por cámara no vista, β = 0.1."""
    b = agg[(agg.tasa_cambio == 0.1) & (agg.dominio != CONTROL)]
    p = b.pivot(index="dominio", columns="condicion", values="bacc").sort_values("ninguna") * 100
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    y = np.arange(len(p))
    for i, (a, d) in enumerate(zip(p["ninguna"], p["jpeg_q85"])):
        ax.plot([a, d], [i, i], color=GRIS, lw=2.5, zorder=1)
    ax.scatter(p["ninguna"], y, s=60, color=NARANJA, label="Sin hacer nada", zorder=3, edgecolor=SUPERFICIE)
    ax.scatter(p["jpeg_q85"], y, s=60, color=AZUL, label="Después de \"fotocopiar\" (JPEG)", zorder=3,
               edgecolor=SUPERFICIE)
    ax.set_yticks(y, p.index); ax.axvline(50, color=TXT2, lw=1, ls="--")
    ax.set_xlim(45, 103); ax.set_xlabel("% de acierto del detector")
    ax.grid(axis="x", color=GRIS, lw=0.5); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.tight_layout(); fig.savefig(dir_fig / "e1s_antes_despues.png", dpi=200); plt.close(fig)


# ---------------------------------------------------------------- utilidades
def notas(s, texto):
    """Guarda el guion de la lámina en las notas del orador."""
    s.notes_slide.notes_text_frame.text = texto


def caja_texto(s, x, y, w, h, titulo, cuerpo, color, tam=14):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid(); r.fill.fore_color.rgb = rgb(color); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True
    tf.text = titulo
    tf.paragraphs[0].font.size = Pt(tam + 3); tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = rgb("#ffffff")
    for linea in cuerpo.split("\n"):
        p = tf.add_paragraph(); p.text = linea; p.font.size = Pt(tam); p.font.color.rgb = rgb("#ffffff")
        p.space_before = Pt(4)
    return r


def filas_investigacion(s, filas, color, y0=1.15, alto=0.92, sep=0.12, tam=14):
    """Filas 'etiqueta | contenido' (pregunta, hipótesis, método, resultado). Misma estructura en la lámina
    de la investigación original y en la propia, para que se comparen una al lado de la otra."""
    for i, (etiqueta, texto) in enumerate(filas):
        y = y0 + i * (alto + sep)
        e = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(y), Inches(2.3), Inches(alto))
        e.fill.solid(); e.fill.fore_color.rgb = rgb(color); e.line.fill.background()
        te = e.text_frame; te.word_wrap = True; te.text = etiqueta
        te.paragraphs[0].font.size = Pt(16); te.paragraphs[0].font.bold = True
        te.paragraphs[0].font.color.rgb = rgb("#ffffff"); te.paragraphs[0].alignment = PP_ALIGN.CENTER
        c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.95), Inches(y), Inches(9.85), Inches(alto))
        c.fill.solid(); c.fill.fore_color.rgb = rgb("#f0efec"); c.line.fill.background()
        tc = c.text_frame; tc.word_wrap = True; tc.text = texto
        tc.paragraphs[0].font.size = Pt(tam); tc.paragraphs[0].font.color.rgb = rgb(TXT)


def flecha(s, x, y, w=0.5, h=0.45):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = rgb(GRIS); a.line.fill.background()


def frase(s, texto, y=6.35, color=AZUL_OSCURO, tam=17):
    """Frase destacada al pie de la lámina (el mensaje que debe recordarse)."""
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(y), Inches(12.3), Inches(0.6))
    r.fill.solid(); r.fill.fore_color.rgb = rgb("#eaf2fc"); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.text = texto
    p = tf.paragraphs[0]; p.font.size = Pt(tam); p.font.bold = True; p.font.color.rgb = rgb(color)
    p.alignment = PP_ALIGN.CENTER


# ---------------------------------------------------------------- presentación
def main():
    csv = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "results" / "piloto_3semillas.csv")
    res = pd.read_csv(csv)
    dir_fig = RAIZ / "results" / "figures"; dir_fig.mkdir(parents=True, exist_ok=True)
    agg = por_camara(res)
    out = analizar(res)
    fig_foto_secreta(dir_fig); fig_camaras(dir_fig); fig_brecha_simple(agg, dir_fig); fig_antes_despues(agg, dir_fig)
    ext = agg[agg.dominio != CONTROL].groupby(["tasa_cambio", "condicion"]).bacc.mean().unstack() * 100
    h1 = out["H1"]

    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    # 1. Portada ------------------------------------------------------------------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    fondo.fill.solid(); fondo.fill.fore_color.rgb = rgb(AZUL_OSCURO); fondo.line.fill.background()
    tf = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(3.6)).text_frame; tf.word_wrap = True
    tf.text = "Un detector de mensajes ocultos que sólo conoce una cámara:"
    tf.paragraphs[0].font.size = Pt(34); tf.paragraphs[0].font.bold = True; tf.paragraphs[0].font.color.rgb = rgb("#ffffff")
    for txt, tam, neg in [("¿podemos hacer que funcione con otras cámaras sin volver a entrenarlo?", 30, True), ("", 10, False),
                          ("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis (Dresden, Kaggle)", 18, False),
                          ("Experimentación Computacional · Módulo 3 · Entrega 1 · Noviembre 2026", 16, False)]:
        p = tf.add_paragraph(); p.text = txt; p.font.size = Pt(tam); p.font.bold = neg
        p.font.color.rgb = rgb("#ffffff" if neg else "#cde2fb")
    franja = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.6), Inches(11.7), Inches(1.1))
    franja.fill.solid(); franja.fill.fore_color.rgb = rgb("#ffffff"); franja.line.fill.background()
    tl = franja.text_frame; tl.word_wrap = True
    for i, (et, url) in enumerate([("Dataset (Kaggle): ", "https://www.kaggle.com/datasets/micscodes/dresden-image-database"),
                                   ("Paper original del dataset: ", "https://doi.org/10.1145/1774088.1774427")]):
        p = tl.paragraphs[0] if i == 0 else tl.add_paragraph()
        r0 = p.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb(TXT)
        r = p.add_run(); r.text = url; r.hyperlink.address = url; r.font.color.rgb = rgb(AZUL)
        for x in (r0, r):
            x.font.size = Pt(15)
    notas(s, "Buenos días. Les voy a contar un problema de seguridad con imágenes, pero lo explico sin "
             "suponer que saben de procesamiento de imágenes. La pregunta en una línea: tengo un detector "
             "que funciona muy bien con fotos de una cámara; ¿puedo hacer que funcione con otras cámaras sin "
             "volver a entrenarlo? Los datos son públicos, de Kaggle (Dresden Image Database).")

    # 2. ¿Qué es esconder un mensaje en una foto? ---------------------------------
    s = nueva(prs, "1. Esconder un mensaje dentro de una foto (esteganografía)", PIE)
    s.shapes.add_picture(str(dir_fig / "e1s_foto_secreta.png"), Inches(0.5), Inches(1.15), width=Inches(8.4))
    vinetas(s, ["Una foto en gris es una tabla de números: cada punto (píxel) tiene un brillo de 0 a 255",
                "Para esconder un mensaje se cambia el brillo de algunos píxeles en ±1",
                "  Ese cambio es invisible para el ojo",
                "Uso real: sacar información de una empresa escondida en fotos (exfiltración)",
                "Estegoanálisis = el \"detector\": decide si una foto trae algo escondido"],
            x=9.1, y=1.2, w=4.0, h=4.9, tam=15)
    frase(s, "Las dos fotos se ven iguales, pero una lleva un mensaje. El detector debe distinguirlas.")
    notas(s, "Una foto digital es una tabla de números. Cada punto, un píxel, tiene un brillo entre 0 y 255. "
             "Para esconder un mensaje basta con subir o bajar en 1 el brillo de algunos píxeles. A la izquierda "
             "la foto original, al centro la misma foto con un mensaje escondido: no se nota. A la derecha "
             "muestro dónde cambió, aumentado para que se vea. Esto se usa, por ejemplo, para sacar información "
             "de una empresa escondida en fotos. El estegoanálisis es el detector que intenta descubrirlo.")

    # 3. ¿Cómo funciona el detector? -------------------------------------------------
    s = nueva(prs, "2. ¿Cómo aprende el detector?", PIE)
    caja_texto(s, 0.5, 1.4, 3.8, 2.6, "Le muestro ejemplos",
               "1,000 fotos limpias\n1,000 fotos con mensaje\n(todas de una cámara Kodak)", AZUL)
    flecha(s, 4.45, 2.45)
    caja_texto(s, 5.1, 1.4, 3.8, 2.6, "Mide la \"textura fina\"",
               "Cómo se relaciona cada píxel con sus vecinos.\nEl mensaje deja una textura un poco más \"ruidosa\"", AZUL)
    flecha(s, 9.05, 2.45)
    caja_texto(s, 9.7, 1.4, 3.1, 2.6, "Decide",
               "¿Limpia o con mensaje?\nCon la misma cámara acierta ≈ 99 %", AQUA)
    vinetas(s, ["Es un detector clásico y conocido (SPAM + ensemble FLD), considerado \"resuelto\" cuando todo viene de la misma cámara",
                "Analogía: un perro detector entrenado en un solo aeropuerto, con un solo tipo de maleta"],
            y=4.3, h=1.9, tam=16)
    frase(s, "Mientras las fotos vengan de la misma cámara, el detector funciona muy bien.")
    notas(s, "El detector aprende con ejemplos: le muestro mil fotos limpias y mil con mensaje, todas de una "
             "cámara Kodak. No mira lo que hay en la foto, sino la 'textura fina': cómo se relaciona cada píxel "
             "con sus vecinos. El mensaje agrega un poquito de ruido y el detector aprende a notarlo. Con fotos "
             "de la misma cámara acierta 99 %. Es como un perro detector entrenado en un solo aeropuerto.")

    # 3. La investigación original (paper del dataset) ---------------------------------
    # Contenido verificado con el resumen del paper (ACM SAC 2010). Es un paper de datos: la pregunta y la
    # hipótesis no aparecen como tales y se reconstruyen del resumen (se dice en la lámina).
    s = nueva(prs, "3. La investigación original: Dresden (Gloe & Böhme, 2010)", PIE)
    filas_investigacion(s, [
        ("Pregunta", "¿Se puede armar una base de fotos pública y controlada para comparar los métodos que "
                     "identifican con qué cámara se tomó una foto?"),
        ("Hipótesis", "Cada cámara deja dos huellas: la de su modelo y la de su unidad. Si varias unidades del "
                      "mismo modelo fotografían las mismas escenas, las dos huellas se pueden estudiar por separado."),
        ("Qué hicieron", "Más de 14,000 fotos de escenas reales en Dresden, en condiciones controladas, con 73 "
                         "cámaras de sólo 25 modelos (varias unidades por modelo, mismas escenas). Además, fotos "
                         "para medir el ruido de cada sensor y la compresión JPEG de cada modelo."),
        ("Qué encontraron", "Validan que la huella del modelo y la de la unidad se pueden separar. Publican la "
                            "base libre para investigación; una copia es la que hoy está en Kaggle.")],
        AZUL_OSCURO, alto=0.95, sep=0.13)
    s2 = s.shapes.add_textbox(Inches(0.5), Inches(5.45), Inches(12.3), Inches(0.8)).text_frame
    s2.word_wrap = True
    s2.text = ("Es un paper que presenta una base de datos: no escribe la pregunta ni la hipótesis como tales; "
               "las reconstruyo de su resumen.")
    s2.paragraphs[0].font.size = Pt(11); s2.paragraphs[0].font.color.rgb = rgb(TXT2)
    par = s2.add_paragraph()
    for et, url in [("Kaggle: ", "https://www.kaggle.com/datasets/micscodes/dresden-image-database"),
                    ("   Paper: ", "https://doi.org/10.1145/1774088.1774427")]:
        r0 = par.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb(TXT)
        r = par.add_run(); r.text = url; r.hyperlink.address = url; r.font.color.rgb = rgb(AZUL)
        for x in (r0, r):
            x.font.size = Pt(11)
    frase(s, "Para ellos, la huella de la cámara es útil: dice de dónde viene una foto.")
    notas(s, "Antes de mi proyecto, la investigación de la que salen los datos: el paper de Gloe y Böhme, de 2010. "
             "Es un paper que presenta una base de datos, así que no escribe una pregunta y una hipótesis como "
             "tales; las reconstruyo de su resumen. La pregunta: ¿se puede armar una base de fotos pública y "
             "controlada para comparar los métodos que identifican con qué cámara se tomó una foto? La hipótesis: "
             "cada cámara deja dos huellas, la de su modelo y la de su unidad, y si varias unidades del mismo "
             "modelo fotografían las mismas escenas, las dos se pueden estudiar por separado. Qué hicieron: más de "
             "14 mil fotos en Dresden con 73 cámaras de sólo 25 modelos, todas con las mismas escenas, y además "
             "fotos para medir el ruido de cada sensor y la compresión de cada modelo. Qué encontraron: validan que "
             "las dos huellas se pueden separar, y publican la base libre; una copia es la que está en Kaggle. "
             "Para ellos la huella de la cámara es algo útil, porque dice de dónde viene una foto.")

    # 4. Mi investigación (misma estructura que la lámina 3) ---------------------------------
    b01 = agg[(agg.tasa_cambio == 0.1) & (agg.condicion == "ninguna")].set_index("dominio").bacc * 100
    ctrl, peor = b01[CONTROL], b01.drop(CONTROL).min()
    s = nueva(prs, "4. Mi investigación: la misma huella, ahora como problema", PIE)
    filas_investigacion(s, [
        ("Parto de Dresden", "Si cada modelo deja su propia huella, un detector entrenado con un solo modelo "
                             "debería confundir la huella de los otros modelos con un mensaje; la de otra unidad "
                             "del mismo modelo, no."),
        ("Pregunta", "P1 · Si entreno el detector sólo con fotos Kodak, ¿recupera parte del acierto perdido cuando "
                     "\"fotocopio\" (recomprimo en JPEG) las fotos de otras cámaras, sin reentrenarlo? "
                     "(P2 ¿por qué funciona? · P3 ¿cuándo? → lámina 8)"),
        ("Hipótesis", "El detector falla porque confunde la huella de cada cámara con un mensaje. Si \"fotocopio\" "
                      "la foto, borro esa huella y el detector recupera parte del acierto perdido (H1–H3 → lámina 8)."),
        ("Cómo lo investigo", "5,167 fotos de 10 modelos de Dresden. Entreno con unidades Kodak 0–2; pruebo con "
                              "otras unidades Kodak (control: mismo modelo) y con 9 modelos nuevos. 6 formas de "
                              "\"traducir\" × 3 tamaños de mensaje × 10 repeticiones, con pruebas fijadas antes."),
        ("Qué muestra el piloto", f"Otra unidad Kodak: {ctrl:.0f} % de acierto; otros modelos: "
                                  f"{ext.loc[0.1, 'ninguna']:.0f} % en promedio (la peor, Canon: {peor:.0f} %): "
                                  "sugiere que engaña la huella del modelo, no la de la unidad. Con la fotocopia Q85: "
                                  f"{ext.loc[0.1, 'ninguna']:.0f} % → {ext.loc[0.1, 'jpeg_q85']:.0f} % "
                                  f"(p = {h1['p']:.2f}, aún no concluyente).")],
        AZUL, alto=0.88, sep=0.1)
    frase(s, "Ellos usan la huella para saber de dónde viene una foto; yo la neutralizo en la copia que revisa el detector, "
          "para que no la confunda con un mensaje.",
          tam=14)
    notas(s, "Mi investigación parte justo de ahí, pero usa la huella al revés. Si Dresden tiene razón y cada modelo "
             "deja su propia huella, un detector de mensajes entrenado con un solo modelo debería confundir la "
             "huella de los otros modelos con un mensaje, y la de otra unidad del mismo modelo no. Mi pregunta: si "
             "entreno sólo con Kodak, ¿el detector recupera parte del acierto perdido cuando fotocopio, o sea "
             "recomprimo en JPEG, las fotos de otras cámaras, sin reentrenarlo? Mi hipótesis: falla porque confunde "
             "la huella con un mensaje, y si borro la huella, recupera parte del acierto. Cómo lo investigo: uso "
             "5,167 fotos de 10 modelos de la misma base; entreno con tres unidades Kodak, pruebo con las otras "
             "unidades Kodak como control y con 9 modelos distintos, y vario la forma de traducir y el tamaño del "
             "mensaje, con 10 repeticiones. El piloto ya apunta a lo que sugiere Dresden: con otra unidad Kodak "
             "acierta 99 %, con otros modelos 84 % en promedio y con la Canon 50 %. Y fotocopiar sube el promedio "
             "a 92 %, aunque todavía no es significativo. En resumen: ellos usan la huella para saber de dónde viene una foto; "
             "yo la neutralizo en la copia que revisa el detector, para que no la confunda con un mensaje. La foto "
             "original no se toca. En las láminas siguientes explico el problema, la idea y "
             "el detalle de las hipótesis.")

    # 5. El problema --------------------------------------------------------------------
    s = nueva(prs, "5. El problema: cada cámara tiene su propio \"acento\"", PIE)
    s.shapes.add_picture(str(dir_fig / "e1s_brecha_simple.png"), Inches(0.4), Inches(1.1), height=Inches(5.1))
    vinetas(s, ["Cada cámara deja una huella: su sensor, su procesamiento y su forma de comprimir la foto",
                "El detector confunde esa huella con un mensaje oculto",
                "  → acusa fotos inocentes: falsas alarmas",
                "Con la Canon acierta 50 %: lo mismo que lanzar una moneda",
                "Nombre técnico: Cover Source Mismatch (CSM)",
                "Reentrenar para cada cámara del mundo no es viable"],
            x=8.5, y=1.2, w=4.6, h=5.0, tam=15)
    frase(s, "Mismo detector, otra cámara: puede pasar de 99 % a 50 % de acierto.", color="#a8431c")
    notas(s, "Este es el problema. Si le paso fotos de otras cámaras, el detector empieza a fallar. Las barras "
             "muestran el % de acierto con cada cámara (datos reales de mi piloto). Con otra Kodak sigue en 99 %, "
             "pero con la Canon baja a 50 %, que es lanzar una moneda. ¿Por qué? Cada cámara tiene su 'acento': "
             "su sensor y su forma de comprimir dejan una huella en la textura, y el detector la confunde con un "
             "mensaje. Entonces acusa fotos inocentes: falsas alarmas. Esto se llama Cover Source Mismatch. Y "
             "reentrenar para cada cámara del mundo no es posible.")

    # 6. La idea --------------------------------------------------------------------------
    s = nueva(prs, "6. La idea: \"traducir\" la foto antes de revisarla", PIE)
    caja_texto(s, 0.5, 1.4, 5.9, 3.0, "Opción A · \"Fotocopiar\" la foto",
               "Volver a guardarla en JPEG con una calidad fija (95, 85 o 75 %).\n"
               "Como fotocopiar todos los documentos en la misma máquina: se borra la huella de la impresora original.",
               AZUL, tam=15)
    caja_texto(s, 6.9, 1.4, 5.9, 3.0, "Opción B · \"Calibrar las mediciones\" (CORAL)",
               "No toco la foto: ajusto los números que mide el detector para que tengan la misma escala que en Kodak.\n"
               "Como calibrar una balanza antes de pesar.",
               AQUA, tam=15)
    vinetas(s, ["En ambos casos el detector NO se vuelve a entrenar: sólo se ajusta lo que entra",
                "Pista de mi tesis doctoral: con una red neuronal, \"fotocopiar\" mejoró el acierto 9 a 15 puntos",
                "  … pero sólo con 2 cámaras. ¿Pasa lo mismo con 9 cámaras y otro detector?"],
            y=4.6, h=1.7, tam=16)
    frase(s, "No cambio el detector; cambio la foto (o sus medidas) para que \"hable con el mismo acento\".")
    notas(s, "Mi idea es no tocar el detector, sino 'traducir' la foto antes de revisarla. Opción A: volver a "
             "guardarla en JPEG con una calidad fija; es como fotocopiar todos los documentos en la misma "
             "máquina, así se pierde la huella de la impresora original. Opción B, llamada CORAL: no toco la "
             "foto, ajusto los números que mide el detector para que estén en la misma escala que en Kodak, como "
             "calibrar una balanza. En mi tesis vi que fotocopiar ayudaba entre 9 y 15 puntos, pero sólo con 2 "
             "cámaras. Por eso aquí lo pruebo en serio con 9.")

    # 7. Por qué recomprimir en JPEG -------------------------------------------------------------
    # Medias de las tablas de luminancia (src/tablas_q_camaras.json): Canon Ixus55 3.0, Kodak 13.8, Nikon D70 17.3.
    s = nueva(prs, "7. ¿Por qué recomprimir en JPEG?", PIE)
    for i, (cam, txt) in enumerate([("Kodak", "compresión media (con ella entrené)"),
                                    ("Canon", "compresión muy suave → deja mucho ruido fino"),
                                    ("Nikon D70", "compresión más fuerte → deja poco ruido fino")]):
        c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.2 + i * 0.7), Inches(3.6), Inches(0.6))
        c.fill.solid(); c.fill.fore_color.rgb = rgb("#f0efec"); c.line.fill.background()
        p = c.text_frame.paragraphs[0]; c.text_frame.word_wrap = True
        r0 = p.add_run(); r0.text = cam + " · "; r0.font.bold = True
        r1 = p.add_run(); r1.text = txt
        for x in (r0, r1):
            x.font.size = Pt(13); x.font.color.rgb = rgb(TXT)
    for x0, (tit, lineas, col) in zip((4.95, 9.2), [
            ("Fotocopia JPEG Q85", [("la misma para todas las cámaras", 14), ("(≈ la compresión de la Kodak, Q87)", 12)], AZUL),
            ("Mismo \"acento\"", [("el detector deja de confundir la huella de la cámara con un mensaje", 14)], AZUL_OSCURO)]):
        b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x0), Inches(1.2), Inches(3.4 if x0 < 9 else 3.6),
                               Inches(2.0))
        b.fill.solid(); b.fill.fore_color.rgb = rgb(col); b.line.fill.background()
        tb = b.text_frame; tb.word_wrap = True; tb.text = tit
        tb.paragraphs[0].font.size = Pt(17); tb.paragraphs[0].font.bold = True
        tb.paragraphs[0].font.color.rgb = rgb("#ffffff"); tb.paragraphs[0].alignment = PP_ALIGN.CENTER
        for txt, tam in lineas:
            p = tb.add_paragraph(); p.text = txt; p.font.size = Pt(tam); p.font.color.rgb = rgb("#ffffff")
            p.alignment = PP_ALIGN.CENTER; p.space_before = Pt(4)
    flecha(s, 4.28, 1.95, w=0.5, h=0.5)
    flecha(s, 8.53, 1.95, w=0.5, h=0.5)
    for i, (tit, txt) in enumerate([
            ("Ataca la causa", "Cada cámara comprime distinto, y eso deja más o menos ruido fino: justo lo que mira el detector."),
            ("Sin reentrenar", "No necesita fotos, etiquetas ni ajustes de la cámara nueva: se aplica a cualquier foto."),
            ("Simple y realista", "Es el formato estándar, toma milisegundos y muchas plataformas ya recomprimen lo que reciben."),
            ("Tiene una perilla", "La calidad (95 → 85 → 75) permite medir si comprimir más ayuda más.")]):
        k = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5 + i * 3.13), Inches(3.45), Inches(2.9), Inches(1.75))
        k.fill.solid(); k.fill.fore_color.rgb = rgb("#f0efec"); k.line.fill.background()
        tk = k.text_frame; tk.word_wrap = True; tk.text = tit
        tk.paragraphs[0].font.size = Pt(16); tk.paragraphs[0].font.bold = True
        tk.paragraphs[0].font.color.rgb = rgb(AZUL_OSCURO)
        p = tk.add_paragraph(); p.text = txt; p.font.size = Pt(14); p.font.color.rgb = rgb(TXT); p.space_before = Pt(4)
    tc = s.shapes.add_textbox(Inches(0.5), Inches(5.35), Inches(12.3), Inches(0.85)).text_frame; tc.word_wrap = True
    r0 = tc.paragraphs[0].add_run(); r0.text = "El costo: "; r0.font.bold = True
    r1 = tc.paragraphs[0].add_run()
    r1.text = ("también borra detalle. Puede bajar un poco el acierto donde ya funcionaba (Nikon, en el piloto) y dañaría "
               "un mensaje que ya esté en la foto; por eso, en el experimento, el mensaje se esconde después.")
    for x in (r0, r1):
        x.font.size = Pt(14); x.font.color.rgb = rgb(TXT2)
    frase(s, "Si todas las fotos pasan por la misma \"fotocopiadora\", el detector deja de ver el acento de cada cámara.",
          tam=16)
    notas(s, "¿Por qué justamente recomprimir en JPEG? Porque buena parte de la huella de cada cámara viene de cómo "
             "comprime sus fotos. La Canon comprime muy suave y deja pasar mucho ruido fino; la Nikon comprime más "
             "fuerte y deja poco; la Kodak con la que entrené está al medio. El detector mira justamente ese ruido "
             "fino, y como un mensaje ±1 también es ruido fino, con la Canon cree ver mensajes donde no los hay. Si "
             "vuelvo a guardar todas las fotos en JPEG con la misma calidad, todas pasan por la misma última etapa "
             "y quedan con un acento parecido; elegí calidad 85 porque es cercana a la compresión de la Kodak. Además "
             "no necesita nada de la cámara nueva, es estándar y rápido, y tiene una perilla, la calidad, para ver si "
             "comprimir más ayuda más. El costo: también borra detalle, puede bajar un poco el acierto donde ya "
             "funcionaba, y dañaría un mensaje que ya esté en la foto; por eso en el experimento el mensaje se "
             "esconde después. Si preguntan por datos: medí el ruido fino de cada cámara; la fotocopia acerca a la "
             "Kodak a las más ruidosas (Canon de 2.3 a 1.3, Pentax de 2.1 a 1.3; Kodak 0.86), pero no es perfecto: en "
             "la Agfa DC-733s el ruido medido sube. Por eso lo pruebo y no lo doy por hecho.")

    # 8. Hipótesis central y sus preguntas -------------------------------------------------------
    s = nueva(prs, "8. La hipótesis que propongo y las preguntas que responde", PIE)
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.15), Inches(12.3), Inches(1.6))
    r.fill.solid(); r.fill.fore_color.rgb = rgb(AZUL_OSCURO); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True
    tf.text = "HIPÓTESIS CENTRAL"
    tf.paragraphs[0].font.size = Pt(13); tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = rgb("#cde2fb")
    p = tf.add_paragraph()
    p.text = ("El detector falla con otras cámaras porque confunde la huella de cada cámara con un mensaje. "
              "Si \"fotocopio\" la foto (la recomprimo en JPEG) antes de revisarla, borro esa huella y el detector "
              "entrenado sólo con Kodak recupera parte del acierto perdido, sin reentrenarlo.")
    p.font.size = Pt(19); p.font.bold = True; p.font.color.rgb = rgb("#ffffff"); p.space_before = Pt(4)
    columnas = [("P1 · ¿Funciona?",
                 "Si \"fotocopio\" las fotos de otras cámaras, ¿el detector recupera parte del acierto perdido?",
                 "H1 · Sí, funciona",
                 "Recomprimir a calidad 85 % sube el acierto en las cámaras nuevas (mensaje mediano)",
                 "Se prueba con: Wilcoxon"),
                ("P2 · ¿Por qué funciona?",
                 "¿Porque la copia se parece a Kodak, o porque cualquier \"fotocopia\" borra la huella?",
                 "H2 · Cualquier fotocopia sirve",
                 "La \"fotocopiadora\" de Kodak y una estándar dan el mismo acierto (±2 puntos)",
                 "Se prueba con: TOST (equivalencia)"),
                ("P3 · ¿Cuándo funciona?",
                 "¿La ayuda depende del tamaño del mensaje escondido?",
                 "H3 · Mejor con mensaje grande",
                 "La mejora sube en orden: mensaje chico < mediano < grande",
                 "Se prueba con: Page (tendencia)")]
    for i, (p_tit, p_txt, h_tit, h_txt, prueba) in enumerate(columnas):
        x = 0.5 + i * 4.2
        q = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.95), Inches(3.9), Inches(1.25))
        q.fill.solid(); q.fill.fore_color.rgb = rgb("#f0efec"); q.line.fill.background()
        tq = q.text_frame; tq.word_wrap = True; tq.text = p_tit
        tq.paragraphs[0].font.size = Pt(16); tq.paragraphs[0].font.bold = True
        tq.paragraphs[0].font.color.rgb = rgb(AZUL_OSCURO)
        pq = tq.add_paragraph(); pq.text = p_txt; pq.font.size = Pt(14); pq.font.color.rgb = rgb(TXT)
        pq.space_before = Pt(3)
        a = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x + 1.7), Inches(4.25), Inches(0.5), Inches(0.35))
        a.fill.solid(); a.fill.fore_color.rgb = rgb(GRIS); a.line.fill.background()
        h = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(4.65), Inches(3.9), Inches(1.55))
        h.fill.solid(); h.fill.fore_color.rgb = rgb(AZUL); h.line.fill.background()
        th = h.text_frame; th.word_wrap = True; th.text = h_tit
        th.paragraphs[0].font.size = Pt(16); th.paragraphs[0].font.bold = True
        th.paragraphs[0].font.color.rgb = rgb("#ffffff")
        for txt, tam, col in [(h_txt, 14, "#ffffff"), (prueba, 12, "#e3eefb")]:
            ph = th.add_paragraph(); ph.text = txt; ph.font.size = Pt(tam); ph.font.color.rgb = rgb(col)
            ph.space_before = Pt(3)
    frase(s, "Una hipótesis central y tres preguntas: cada pregunta tiene su hipótesis y su prueba estadística.", tam=16)
    notas(s, "Esta es la idea central del proyecto en una frase. Mi hipótesis: el detector falla con otras cámaras "
             "porque confunde la huella de cada cámara con un mensaje; si fotocopio la foto, es decir, la recomprimo "
             "en JPEG antes de revisarla, borro esa huella y el detector entrenado sólo con Kodak recupera parte "
             "del acierto perdido, sin reentrenarlo. De esa hipótesis salen tres preguntas, y cada una tiene su respuesta "
             "esperada. P1, ¿funciona?: espero que sí, que recomprimir a calidad 85 suba el acierto; lo pruebo con "
             "Wilcoxon. P2, ¿por qué funciona?: si es porque borra la huella, no debería hacer falta imitar a Kodak; "
             "cualquier fotocopia debería servir igual; lo pruebo con TOST, que es una prueba de equivalencia. "
             "P3, ¿cuándo funciona?: espero que ayude más mientras más grande sea el mensaje; lo pruebo con Page, "
             "que revisa si la mejora sube en orden. En la lámina siguiente muestro qué resultado haría falsa a "
             "cada una.")

    # 9. Cómo pruebo cada hipótesis ------------------------------------------------------------
    s = nueva(prs, "9. Cómo pruebo cada hipótesis (se pueden demostrar falsas)", PIE)
    tabla_pptx(s, [["", "Qué afirmo, en simple", "Cómo lo compruebo", "Es falsa si…"],
                   ["H1", "\"Fotocopiar\" a calidad 85 % sube el acierto en las cámaras nuevas",
                    "Wilcoxon: ¿en la mayoría de las 9 cámaras mejora?", "no mejora o empeora en la mayoría"],
                   ["H2", "No importa usar la \"fotocopiadora\" de Kodak: una estándar da lo mismo",
                    "TOST: demuestra que son iguales (±2 puntos)", "la de Kodak gana por más de 2 puntos"],
                   ["H3", "Mientras más grande el mensaje, más ayuda fotocopiar",
                    "Page: ¿la mejora sube en orden: chico < mediano < grande?", "la mejora no sube o se invierte"]],
               0.5, 1.35, 12.3, anchos=[0.7, 4.6, 4.1, 2.9], tam=13)
    vinetas(s, ["Cada cámara nueva cuenta como un \"paciente\": 9 cámaras, cada una medida 10 veces y promediada",
                "Regla: acepto un efecto sólo si p < 0.05, con corrección de Holm porque hago 3 pruebas",
                "Las hipótesis se escribieron ANTES de la corrida final (preregistradas)",
                "Lo que NO pregunto: si otra cámara hace fallar al detector (eso ya se sabe; aquí sólo lo verifico con el control Kodak)"],
            y=3.95, h=1.75, tam=15)
    s2 = s.shapes.add_textbox(Inches(0.5), Inches(5.65), Inches(12.3), Inches(0.6)).text_frame; s2.word_wrap = True
    s2.text = ("Versión técnica: detector SPAM + ensemble FLD entrenado con Kodak M1063; normalización JPEG (Q95/Q85/Q75, "
               "tabla Kodak) vs. CORAL; diseño leave-camera-out con 9 cámaras no vistas.")
    s2.paragraphs[0].font.size = Pt(12); s2.paragraphs[0].font.color.rgb = rgb(TXT2)
    frase(s, "Cada hipótesis dice de antemano qué resultado la haría falsa.")
    notas(s, "Ahora, cómo pruebo cada hipótesis y qué resultado la haría falsa. H1: fotocopiar a calidad 85 % "
             "sube el acierto; uso Wilcoxon, que básicamente revisa si en la mayoría de las 9 cámaras mejora y "
             "cuánto, sin suponer distribución normal. H2: da lo mismo usar la configuración de Kodak que una "
             "estándar; aquí uso TOST, porque para afirmar que dos cosas son iguales no basta con 'no encontrar "
             "diferencia', hay que demostrar que la diferencia es menor a 2 puntos. H3: mientras más grande el "
             "mensaje, más ayuda; Page revisa si la mejora sube en orden. Cada cámara es como un paciente: son 9. "
             "Uso p < 0.05 con corrección de Holm porque hago 3 pruebas, y todo se fijó antes de la corrida final.")

    # 10. El experimento ----------------------------------------------------------------------------
    s = nueva(prs, "10. El experimento, paso a paso", PIE)
    pasos = [("1. Entreno UNA vez\ncon fotos Kodak", AZUL), ("2. Tomo fotos de\nuna cámara nueva", AZUL),
             ("3. Las \"traduzco\"\n(o no, para comparar)", NARANJA), ("4. Escondo el mensaje\nDESPUÉS", NARANJA),
             ("5. El detector\ndecide", AQUA), ("6. Cuento aciertos\ny falsas alarmas", AQUA)]
    for i, (t, c) in enumerate(pasos):
        caja(s, 0.5 + i * 2.1, 1.4, 1.9, 1.5, t, c)
    tabla_pptx(s, [["Lo que varío", "Opciones"],
                   ["Forma de \"traducir\"", "nada · fotocopia 95 % · 85 % · 75 % · fotocopia tipo Kodak · CORAL"],
                   ["Tamaño del mensaje", "chico (5 % de píxeles) · mediano (10 %) · grande (40 %)"],
                   ["Cámara de prueba", "9 cámaras nuevas + otra Kodak como control"],
                   ["Repeticiones", "10 (con distinto azar cada vez)"]],
               0.5, 3.25, 12.3, anchos=[3.0, 9.3], tam=13)
    frase(s, "6 formas × 3 tamaños × 10 cámaras × 10 repeticiones = 1,800 mediciones")
    notas(s, "El experimento: entreno una sola vez con Kodak. Tomo las fotos de una cámara nueva, las traduzco "
             "(o no, para tener con qué comparar), recién ahí escondo el mensaje, y el detector decide. Cuento "
             "aciertos y falsas alarmas. Vario la forma de traducir (6 opciones), el tamaño del mensaje (3), la "
             "cámara (9 nuevas más otra Kodak de control) y repito 10 veces. Son 1,800 mediciones. La medida "
             "principal es el % de acierto balanceado (BACC): promedia el acierto en fotos limpias y con mensaje, "
             "así 50 % es azar.")

    # 11. Piloto -----------------------------------------------------------------------------------------
    s = nueva(prs, "11. Primeros resultados (piloto con datos reales)", PIE)
    s.shapes.add_picture(str(dir_fig / "e1s_antes_despues.png"), Inches(0.4), Inches(1.1), height=Inches(5.1))
    vinetas(s, [f"Promedio de las 9 cámaras: {ext.loc[0.1, 'ninguna']:.0f} % → {ext.loc[0.1, 'jpeg_q85']:.0f} % al \"fotocopiar\"",
                "Ayuda mucho donde el detector fallaba (Canon, Agfa DC-733s, Pentax)",
                "Pero cuesta un poco donde ya funcionaba (Nikon)",
                "La \"fotocopia tipo Kodak\" empeora la Fujifilm: H2 podría resultar falsa",
                f"Ojo: p = {h1['p']:.2f} → aún NO es significativo (sólo 3 repeticiones)"],
            x=8.5, y=1.2, w=4.6, h=5.0, tam=15)
    frase(s, "Parece que funciona, pero todavía no lo afirmo: falta la corrida completa con datos nuevos.")
    notas(s, "Ya tengo un piloto con datos reales y 3 repeticiones. Naranja es sin hacer nada, azul es después de "
             "fotocopiar. En promedio el acierto sube de 84 a 92 %. Ayuda mucho donde el detector fallaba, como la "
             "Canon, pero cuesta un poco donde ya funcionaba, como las Nikon. Y la fotocopia tipo Kodak empeora la "
             "Fujifilm, así que H2 podría salir falsa: el resultado no es obvio. Importante: el p da 0.08, o sea "
             "todavía no es significativo. Es un piloto para ver que todo funciona; la prueba real se hace con "
             "10 repeticiones y semillas nuevas.")

    # 12. Cómo está hecho ---------------------------------------------------------------------------------
    s = nueva(prs, "12. Cómo está implementado", PIE)
    vinetas(s, ["Python en GitHub + Google Colab: cualquiera abre el notebook, aprieta \"Run All\" y lo reproduce",
                "  Estructura del curso: notebooks/ · src/ · results/",
                "Rápido: el piloto completo tomó 3.5 minutos; la corrida final tomará ≈ 12 minutos",
                "  numba (código compilado), numpy vectorizado y Dask (procesamiento en paralelo)",
                "Las pruebas estadísticas están programadas aparte y se aplican tal como se preregistraron",
                "  Así evito \"buscar\" el resultado después de ver los datos"], tam=18)
    notas(s, "Todo está en Python, en GitHub y Colab: cualquiera puede apretar Run All y reproducirlo. Es rápido: "
             "el piloto tomó tres minutos y medio. Las pruebas estadísticas están programadas aparte y se aplican "
             "exactamente como las fijé antes, para no buscar el resultado después de ver los datos.")

    # 13. Limitaciones y plan -------------------------------------------------------------------------------
    s = nueva(prs, "13. Limitaciones y plan de trabajo", PIE)
    vinetas(s, ["9 cámaras es poco → uso pruebas exactas y reporto el tamaño del efecto, no sólo el p",
                "La forma de esconder el mensaje es simple; los métodos modernos son más \"astutos\" (extensión futura)",
                "Mido también las falsas alarmas: en la práctica casi ninguna foto trae mensaje, y acusar inocentes es el costo real",
                "El mensaje se esconde DESPUÉS de \"fotocopiar\": es el caso favorable. Si la foto ya trae el mensaje, "
                "la fotocopia también lo daña → lo mido aparte como prueba exploratoria (E4)"],
            y=1.2, h=2.9, tam=15)
    tabla_pptx(s, [["Fecha", "Entrega", "Qué haré"],
                   ["24 nov", "E1 Proyecto", "Pregunta, hipótesis y piloto (hoy)"],
                   ["1 dic", "E2 Prueba de concepto", "Notebook en Colab que corre de principio a fin"],
                   ["8 dic", "E3 Avance", "Corrida completa con 10 repeticiones y pruebas H1–H3"],
                   ["15 dic", "E4 Final", "Robustez (incluye fotocopiar una foto que ya trae el mensaje), figuras y reporte final"]],
               0.5, 3.4, 12.3, anchos=[1.6, 3.0, 7.7], tam=14)
    notas(s, "Limitaciones: 9 cámaras es poco, por eso uso pruebas exactas y tamaños de efecto. La forma de "
             "esconder el mensaje es simple; los métodos modernos son más astutos y quedan como extensión. Y mido "
             "las falsas alarmas porque en la vida real casi ninguna foto trae mensaje. Una limitación importante: "
             "en mi diseño el mensaje se esconde después de fotocopiar, así que mido si el detector funciona cuando "
             "la foto ya no trae la huella de su cámara. Es el caso favorable. Si quien vigila recomprime una foto "
             "que ya trae el mensaje, la fotocopia también daña el mensaje y el detector podría perderlo. Ese caso "
             "lo mido aparte, como prueba exploratoria en la entrega final. El plan: la próxima semana el notebook "
             "en Colab, luego la corrida completa, y al final el reporte.")

    # 12. Resumen ------------------------------------------------------------------------------------------
    s = nueva(prs, "En resumen", PIE)
    for i, (t, c, col) in enumerate([("El problema", "Un detector de mensajes ocultos entrenado con una cámara se equivoca con otras: acusa fotos inocentes.", NARANJA),
                                     ("La idea", "\"Traducir\" la foto (fotocopiar en JPEG) o calibrar sus medidas, sin reentrenar el detector.", AZUL),
                                     ("Cómo lo pruebo", "9 cámaras nuevas, 3 hipótesis falsables y pruebas estadísticas fijadas de antemano.", AQUA)]):
        caja_texto(s, 0.5 + i * 4.2, 1.6, 3.9, 3.6, t, c, col, tam=17)
    frase(s, "Gracias. ¿Preguntas?", y=5.7, tam=24)
    notas(s, "En resumen: el detector entrenado con una cámara se equivoca con otras. Mi idea es traducir la foto "
             "antes de revisarla, sin reentrenar. Y lo pruebo con 9 cámaras, 3 hipótesis falsables y pruebas "
             "estadísticas fijadas de antemano. Gracias, quedo atento a preguntas.")

    # 13. Glosario (respaldo) ---------------------------------------------------------------------------------
    s = nueva(prs, "Respaldo: glosario", PIE)
    tabla_pptx(s, [["Término", "En simple"],
                   ["Esteganografía / estegoanálisis", "Esconder un mensaje en una imagen / detectar si lo hay"],
                   ["Píxel", "Cada punto de la foto; en gris tiene un brillo de 0 (negro) a 255 (blanco)"],
                   ["Cover Source Mismatch (CSM)", "El detector se entrenó con fotos de una cámara y se prueba con otra"],
                   ["JPEG / calidad Q", "Formato que comprime la foto; Q más bajo = más compresión"],
                   ["CORAL", "Ajusta la escala de las medidas del detector para que coincidan con las de entrenamiento"],
                   ["BACC (acierto balanceado)", "Promedio del acierto en fotos limpias y con mensaje; 50 % = azar"],
                   ["Falsa alarma (FPR)", "Foto limpia acusada de tener mensaje"],
                   ["β (payload)", "Proporción de píxeles modificados = tamaño del mensaje"],
                   ["SPAM + ensemble FLD", "El detector clásico: mide la textura fina y decide con muchos clasificadores lineales"]],
               0.5, 1.3, 12.3, anchos=[3.8, 8.5], tam=13)
    notas(s, "Lámina de respaldo: úsala sólo si alguien pregunta por un término.")

    # 14. Referencias ----------------------------------------------------------------------------------------
    s = nueva(prs, "Referencias", PIE)
    vinetas(s, ["Gloe & Böhme (2010). The 'Dresden Image Database' for benchmarking digital image forensics. ACM SAC.",
                "Pevný, Bas & Fridrich (2010). Steganalysis by subtractive pixel adjacency matrix. IEEE TIFS 5(2).",
                "Kodovský, Fridrich & Holub (2012). Ensemble classifiers for steganalysis of digital media. IEEE TIFS 7(2).",
                "Lubenko & Ker (2012). Steganalysis with mismatched covers: Do simple classifiers help? ACM MM&Sec.",
                "Kodovský, Sedighi & Fridrich (2014). Study of cover source mismatch in steganalysis and ways to mitigate its impact. Proc. SPIE 9028.",
                "Sun, Feng & Saenko (2016). Return of frustratingly easy domain adaptation. AAAI.",
                "Li et al. (2016). Revisiting batch normalization for practical domain adaptation. arXiv:1603.04779.",
                "Giboulot, Cogranne & Bas (2018). Steganalysis into the wild: How to define a source? Electronic Imaging.",
                "Boroumand, Chen & Fridrich (2019). Deep residual network for steganalysis of digital images. IEEE TIFS 14(5)."], tam=13)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega1_Modulo3_simple.pptx"
    prs.save(destino)
    print("Presentación:", destino)


if __name__ == "__main__":
    main()
