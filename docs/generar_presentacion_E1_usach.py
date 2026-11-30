"""
Versión con la PLANTILLA INSTITUCIONAL USACH (16:9, variante A) de la presentación divulgativa de la
Entrega 1. Mismo contenido que generar_presentacion_E1_simple.py, más una sección nueva que explica en
simple los algoritmos de esteganografía (LSB, ±1, HILL, S-UNIWARD) y de estegoanálisis (χ², SPAM, SRM, CNN).

Uso (desde la raíz del repositorio):
    python docs/generar_presentacion_E1_usach.py results/piloto_3semillas.csv
"""
import copy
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
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Inches, Pt
from scipy.ndimage import convolve, uniform_filter

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))
import generar_presentacion_E1 as base  # noqa: E402
from generar_presentacion_E1 import GRIS, SUPERFICIE, TXT, TXT2, rgb  # noqa: E402
from src.analisis import CONTROL, analizar, por_camara  # noqa: E402
from src.data_loader import leer_gris  # noqa: E402
from src.transformaciones import insertar_pm1  # noqa: E402

PIE = "Experimentación Computacional · Módulo 3 · Entrega 1"
# Plantilla institucional: ../Plantilla PPT 16-9 A.pptx (carpeta del módulo, junto al repositorio).
PLANTILLA = RAIZ.parent / "Plantilla PPT 16-9 A.pptx"

# Paleta USACH (muestreada de la plantilla): turquesa institucional, azul de las franjas y naranjo #SOMOSUSACH.
AZUL = "#00877d"         # color principal (turquesa USACH)
AZUL_OSCURO = "#00625a"  # turquesa oscuro: frases y títulos de tarjetas
AQUA = "#198ccd"         # azul de las franjas de la plantilla
NARANJA = "#e07a00"      # naranjo USACH
FONDO_FRASE = "#e2f3f1"
# Los ayudantes heredados (caja, tabla_pptx, vinetas) leen los colores del módulo base: se alinean aquí.
base.AZUL, base.AQUA, base.NARANJA = AZUL, AQUA, NARANJA
caja, tabla_pptx, vinetas = base.caja, base.tabla_pptx, base.vinetas


# ---------------------------------------------------------------- plantilla USACH
def abrir_plantilla():
    """Abre la plantilla y devuelve (prs, lámina de portada, lámina 'triángulo' de cierre).
    Las dos láminas de ejemplo tienen el fondo institucional (EMF) incrustado en la propia lámina."""
    prs = Presentation(str(PLANTILLA))
    return prs, prs.slides[0], prs.slides[1]


def clonar_fondo(prs, origen):
    """Crea una lámina nueva con el mismo diseño y fondo (imagen) que 'origen'."""
    s = prs.slides.add_slide(origen.slide_layout)
    bg = copy.deepcopy(origen._element.cSld.bg)
    rid_orig = bg.xpath(".//a:blip/@r:embed")[0]
    rid = s.part.relate_to(origen.part.related_part(rid_orig), RT.IMAGE)
    bg.xpath(".//a:blip")[0].set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed", rid)
    s._element.cSld.insert(0, bg)
    for ph in list(s.placeholders):  # el diseño de origen no trae marcadores útiles
        ph._element.getparent().remove(ph._element)
    return s


def mover_lamina(prs, lamina, posicion):
    """Mueve 'lamina' a la posición indicada (0 = primera) en el orden de la presentación."""
    lst = prs.slides._sldIdLst
    sid = [x for x in lst if prs.part.related_part(x.rId) is lamina.part][0]
    lst.remove(sid); lst.insert(posicion, sid)


def texto(s, x, y, w, h, parrafos, align=PP_ALIGN.LEFT):
    """Caja de texto con varios párrafos: lista de (texto, tamaño, negrita, color)."""
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame; tf.word_wrap = True
    for i, (t, tam, neg, col) in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = t; p.font.size = Pt(tam); p.font.bold = neg; p.font.color.rgb = rgb(col); p.alignment = align
    return tf


def nueva(prs, titulo, seccion=None):
    """Lámina de contenido sobre el diseño 'Solo el título' de la plantilla (logo arriba a la izquierda,
    franjas azules y skyline del campus). El título se ubica a la derecha del logo."""
    s = prs.slides.add_slide(prs.slide_layouts.get_by_name("Solo el título"))
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(2.15), Inches(0.22), Inches(10.75), Inches(0.75)
    tf = t.text_frame; tf.word_wrap = True; tf.text = titulo
    p = tf.paragraphs[0]; p.font.size = Pt(24); p.font.bold = True; p.font.color.rgb = rgb(AZUL_OSCURO)
    p.alignment = PP_ALIGN.LEFT
    if seccion:
        t2 = s.shapes.add_textbox(Inches(0.5), Inches(7.0), Inches(7.6), Inches(0.35)).text_frame
        t2.text = seccion; t2.paragraphs[0].font.size = Pt(10); t2.paragraphs[0].font.color.rgb = rgb(TXT2)
    return s


# ---------------------------------------------------------------- algoritmos (figuras)
KB = np.array([[-1, 2, -1], [2, -4, 2], [-1, 2, -1]], dtype=float)  # filtro de alta frecuencia (Ker–Böhme)


def costo_hill(img):
    """Costo HILL (Li et al., 2014): filtro de alta frecuencia → |·| promediado 3×3 → inverso → suavizado 15×15.
    Costo bajo = zona con textura (cambiar ahí es barato); costo alto = zona lisa."""
    r = np.abs(convolve(img.astype(float), KB, mode="reflect"))
    return uniform_filter(1.0 / (uniform_filter(r, 3, mode="reflect") + 1e-10), 15, mode="reflect")


def simular_insercion(costo, carga, rng):
    """Inserción ±1 óptima simulada (como lo haría STC): probabilidad de cambio p = e^{-λρ}/(1+2e^{-λρ}),
    con λ elegido para esconder 'carga' bits por píxel. Devuelve el mapa de cambios {-1, 0, +1}."""
    def bits(lam):
        e = np.exp(-lam * costo); p = e / (1 + 2 * e); p0 = 1 - 2 * p
        h = -2 * p * np.log2(np.clip(p, 1e-30, 1)) - p0 * np.log2(np.clip(p0, 1e-30, 1))
        return h.sum(), p
    lo, hi = 1e-6, 1e6
    for _ in range(80):  # bisección en escala logarítmica
        lam = np.sqrt(lo * hi); h, _ = bits(lam)
        lo, hi = (lam, hi) if h > carga * costo.size else (lo, lam)
    _, p = bits(lam)
    u = rng.random(costo.shape)
    return np.where(u < p, 1, np.where(u < 2 * p, -1, 0))


def fig_lsb_histograma(dir_fig):
    """Histograma de una foto real y su histograma ESPERADO tras LSB 'reemplazo' a carga completa: cada par
    (2k, 2k+1) queda con la misma altura, (h[2k] + h[2k+1]) / 2. Es exactamente lo que compara la prueba χ²
    (en una sola foto de 256×256 el azar del muestreo tapa el efecto a simple vista; el valor esperado no)."""
    ruta = sorted((RAIZ / "data" / "raw" / "Cover").glob("*Kodak_M1063_0_*.png"))[5]
    h = np.bincount(leer_gris(ruta).ravel(), minlength=256).astype(float)
    esperado = np.repeat((h[0::2] + h[1::2]) / 2, 2)
    v = np.arange(104, 122)
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4), sharey=True)
    for ax, hh, tit, col in [(axs[0], h[v], "Foto original", AZUL),
                             (axs[1], esperado[v], "Tras LSB (esperado): pares iguales", NARANJA)]:
        ax.bar(v, hh, color=col, width=0.85)
        ax.set_title(tit, fontsize=12, color=TXT); ax.set_xlabel("brillo del píxel", fontsize=10)
        ax.set_xticks(v[::2])
        ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=9)
    axs[0].set_ylabel("cantidad de píxeles", fontsize=10)
    fig.tight_layout(); fig.savefig(dir_fig / "e1u_lsb_histograma.png", dpi=200); plt.close(fig)


def fig_adaptativo(dir_fig):
    """Foto real, mapa de costo HILL y dónde quedan los cambios: ±1 al azar vs. HILL (misma carga)."""
    ruta = sorted((RAIZ / "data" / "raw" / "Cover").glob("*Kodak_M1063_0_*.png"))[5]
    cover = leer_gris(ruta)
    costo = costo_hill(cover)
    # Sólo para mostrar: en zonas planas o saturadas el costo HILL es "infinito"; se acota para que el mapa se lea.
    r = np.abs(convolve(cover.astype(float), KB, mode="reflect"))
    costo_vis = np.log10(uniform_filter(1.0 / (uniform_filter(r, 3, mode="reflect") + 1.0), 15, mode="reflect"))
    rng = np.random.default_rng(0)
    carga = 0.2  # bits por píxel
    hill = np.abs(simular_insercion(costo, carga, rng))
    azar = np.zeros(cover.size, dtype=int)  # ±1 no adaptativo con el MISMO número de cambios que HILL
    azar[rng.choice(cover.size, int(hill.sum()), replace=False)] = 1
    azar = azar.reshape(cover.shape)
    fig, axs = plt.subplots(1, 4, figsize=(12.4, 3.5))
    paneles = [(cover, "1. Foto original", "gray", (0, 255)),
               (costo_vis, "2. Costo de cambiar cada píxel\n(oscuro = barato, hay textura)", "magma", None),
               (azar, "3. ±1 al azar: cambios\nrepartidos por todas partes", "Greys", (0, 1)),
               (hill, "4. HILL: cambios sólo\ndonde hay textura", "Greys", (0, 1))]
    for ax, (img, tit, cmap, lim) in zip(axs, paneles):
        kw = {} if lim is None else dict(vmin=lim[0], vmax=lim[1])
        ax.imshow(img, cmap=cmap, interpolation="nearest", **kw)
        ax.set_title(tit, fontsize=11, color=TXT, pad=6); ax.axis("off")
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(dir_fig / "e1u_adaptativo.png", dpi=200); plt.close(fig)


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
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(dir_fig / "e1u_foto_secreta.png", dpi=200); plt.close(fig)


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
    fig.tight_layout(); fig.savefig(dir_fig / "e1u_camaras.png", dpi=200); plt.close(fig)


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
    fig.tight_layout(); fig.savefig(dir_fig / "e1u_brecha_simple.png", dpi=200); plt.close(fig)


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
    fig.tight_layout(); fig.savefig(dir_fig / "e1u_antes_despues.png", dpi=200); plt.close(fig)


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
    r.fill.solid(); r.fill.fore_color.rgb = rgb(FONDO_FRASE); r.line.fill.background()
    tf = r.text_frame; tf.word_wrap = True; tf.text = texto
    p = tf.paragraphs[0]; p.font.size = Pt(tam); p.font.bold = True; p.font.color.rgb = rgb(color)
    p.alignment = PP_ALIGN.CENTER


def tarjeta(s, x, y, w, h, titulo, cuerpo, fondo="#f0efec", col_tit=None, col_txt=TXT, tam=13):
    """Tarjeta redondeada con título en negrita y un párrafo de cuerpo."""
    k = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    k.adjustments[0] = 0.08
    k.fill.solid(); k.fill.fore_color.rgb = rgb(fondo); k.line.fill.background()
    tk = k.text_frame; tk.word_wrap = True; tk.text = titulo
    tk.margin_left = tk.margin_right = Inches(0.12)
    tk.paragraphs[0].font.size = Pt(tam + 2); tk.paragraphs[0].font.bold = True
    tk.paragraphs[0].font.color.rgb = rgb(col_tit or AZUL_OSCURO)
    p = tk.add_paragraph(); p.text = cuerpo; p.font.size = Pt(tam); p.font.color.rgb = rgb(col_txt)
    p.space_before = Pt(4)
    return k


# ---------------------------------------------------------------- sección A: algoritmos en simple
def seccion_algoritmos(prs, triangulo, dir_fig):
    """Separador + 4 láminas (A1–A4) que explican en simple cómo se esconde y cómo se detecta."""
    # Separador: copia del diseño 'triángulo' de la plantilla
    s = clonar_fondo(prs, triangulo)
    texto(s, 6.3, 1.9, 6.6, 3.6,
          [("Sección A · en simple", 16, True, NARANJA),
           ("Los algoritmos: cómo se esconde un mensaje y cómo se detecta", 34, True, AZUL_OSCURO),
           ("", 8, False, TXT),
           ("Esconder: LSB · ±1 · HILL · S-UNIWARD", 18, False, TXT),
           ("Detectar: χ² · SPAM · SRM · redes neuronales", 18, False, TXT)])
    notas(s, "Antes de entrar a mi investigación, un paréntesis corto para que todos manejemos los mismos nombres. "
             "En esteganografía hay una carrera entre quien esconde y quien detecta. Voy a mostrar los algoritmos "
             "más conocidos de cada lado, en simple: primero cómo se esconde (LSB, ±1, HILL, S-UNIWARD) y luego "
             "cómo se detecta (χ², SPAM, SRM y redes neuronales).")

    # A1. LSB y ±1
    s = nueva(prs, "A1. Lo más simple: LSB, cambiar el último bit", PIE)
    tabla_pptx(s, [["Brillo", "En binario", "Bit a esconder", "Resultado"],
                   ["154", "1001101[0]", "1", "155"],
                   ["87", "1010111[1]", "0", "86"],
                   ["200", "1100100[0]", "0", "200 (no cambia)"]],
               0.5, 1.2, 6.3, anchos=[1.1, 1.9, 1.5, 1.8], tam=14)
    tarjeta(s, 0.5, 3.0, 6.3, 1.45, "LSB reemplazo (el clásico)",
            "El último bit (el menos significativo) se reemplaza por un bit del mensaje. Cambia el brillo a lo "
            "más en 1: invisible. Un par siempre sube, un impar siempre baja.", tam=14)
    tarjeta(s, 0.5, 4.6, 6.3, 1.55, "LSB matching o ±1 (el de mi proyecto)",
            "Si el bit no coincide, se suma o se resta 1 al azar. Lleva el mismo mensaje, pero ya no deja la "
            "huella de los pares: hace falta un detector más fino (SPAM).", fondo=AZUL, col_tit="#ffffff",
            col_txt="#ffffff", tam=14)
    s.shapes.add_picture(str(dir_fig / "e1u_lsb_histograma.png"), Inches(7.05), Inches(1.2), width=Inches(5.8))
    texto(s, 7.05, 3.55, 5.8, 2.6,
          [("¿Por qué el reemplazo se delata?", 16, True, AZUL_OSCURO),
           ("Como cada par sólo puede pasar a su impar vecino (y al revés), el número de píxeles con brillo "
            "2k y 2k+1 se empareja: aparecen \"escalones\" en el histograma.", 14, False, TXT),
           ("Las pruebas χ² (1999) y RS (2001) miden esos escalones y lo detectan casi siempre.", 14, False, TXT)])
    frase(s, "Esconder es fácil; esconder sin dejar huella estadística es lo difícil.")
    notas(s, "El método más antiguo es LSB: cada brillo es un número en binario, y el último bit casi no importa "
             "visualmente. Se reemplaza por un bit del mensaje: 154 termina en 0; si quiero esconder un 1, queda "
             "155. El problema es que el reemplazo es asimétrico: un par sólo puede subir y un impar sólo puede "
             "bajar. Entonces los pares de valores vecinos se emparejan y el histograma queda con escalones, que "
             "es lo que ven a la derecha: el histograma de una foto real de mi base y el que se espera después de LSB, con los pares parejos. La prueba chi-cuadrado y el análisis RS "
             "detectan eso casi siempre. La mejora simple es LSB matching, o ±1: si el bit no coincide, sumo o "
             "resto 1 al azar. Lleva el mismo mensaje pero ya no deja escalones. Es el que uso en mi proyecto, y "
             "por eso necesito un detector más fino, SPAM.")

    # A2. Adaptativos: HILL y S-UNIWARD
    s = nueva(prs, "A2. Esconder donde no se nota: HILL y S-UNIWARD", PIE)
    s.shapes.add_picture(str(dir_fig / "e1u_adaptativo.png"), Inches(0.5), Inches(1.1), width=Inches(12.3))
    for i, (tit, txt) in enumerate([
            ("1 · Cada píxel tiene un \"costo\"",
             "Cambiar un píxel en una zona lisa (cielo, pared) se nota; en una zona con textura (hojas, pasto) se "
             "pierde entre el ruido natural."),
            ("2 · Se minimiza el costo total",
             "Un código especial (STC) elige qué píxeles cambiar para llevar el mensaje tocando casi sólo los "
             "baratos."),
            ("3 · HILL vs. S-UNIWARD",
             "Misma idea, distinta regla de costo: HILL usa un filtro de bordes y suaviza; S-UNIWARD usa filtros "
             "de ondículas (wavelets) en 3 direcciones.")]):
        tarjeta(s, 0.5 + i * 4.2, 4.65, 3.9, 1.55, tit, txt, tam=13)
    frase(s, "Mismo mensaje, mismos cambios ±1… pero puestos donde el detector menos los espera.")
    notas(s, "La generación moderna es la esteganografía adaptativa. La idea: no todos los píxeles son iguales. "
             "En la figura, a la izquierda una foto real; al lado, el mapa de costo de HILL: oscuro es barato, "
             "donde hay textura. Las dos imágenes de la derecha tienen exactamente el mismo número de cambios: "
             "con ±1 al azar los cambios están en todas partes, incluso en zonas lisas donde son fáciles de "
             "notar; con HILL quedan concentrados en las texturas. Para elegir qué píxeles cambiar se usa un "
             "código, STC, que lleva el mensaje minimizando el costo total. HILL y S-UNIWARD son de 2014 y "
             "difieren sólo en cómo calculan el costo: HILL con un filtro de bordes simple, S-UNIWARD con "
             "filtros wavelet en tres direcciones. Antes vinieron HUGO y WOW con la misma filosofía.")

    # A3. Comparación de los algoritmos de inserción
    s = nueva(prs, "A3. Comparación en simple: ¿qué tan difícil es detectarlos?", PIE)
    tabla_pptx(s, [["Algoritmo", "Año", "Idea en simple", "Dónde cambia", "Dificultad para detectarlo"],
                   ["LSB reemplazo", "años 90", "Reemplaza el último bit por el del mensaje", "Cualquier píxel",
                    "Muy fácil (χ², RS)"],
                   ["±1 / LSB matching", "≈ 2000", "Si el bit no coincide, ±1 al azar", "Cualquier píxel",
                    "Fácil con SPAM ← mi proyecto"],
                   ["HUGO · WOW", "2010 · 2012", "Primeros adaptativos: el costo depende de la textura",
                    "Zonas con textura", "Difícil"],
                   ["S-UNIWARD", "2014", "Costo con filtros wavelet (existe J-UNIWARD para JPEG)",
                    "Bordes y texturas", "Muy difícil (necesita SRM o redes)"],
                   ["HILL", "2014", "Costo con un filtro de bordes + suavizado: agrupa los cambios",
                    "Texturas (agrupado)", "Muy difícil (suele superar a S-UNIWARD)"]],
               0.5, 1.2, 12.3, anchos=[2.1, 1.3, 4.0, 2.1, 2.8], tam=13)
    vinetas(s, ["Se comparan con la misma carga (p. ej., 0.4 bits por píxel) y el mismo detector: gana el que hace "
                "equivocarse más al detector",
                "Todos cambian el brillo en ±1 como máximo: la diferencia está en DÓNDE ponen los cambios",
                "Mi proyecto usa ±1 a propósito: es simple y controlado para aislar el efecto de la cámara; HILL "
                "y S-UNIWARD son la extensión natural (E4 / trabajo futuro)"],
            y=4.35, h=1.9, tam=14)
    frase(s, "De arriba hacia abajo: los cambios son los mismos, pero cada vez mejor escondidos.")
    notas(s, "Esta tabla resume los algoritmos de inserción en orden histórico. LSB reemplazo es muy fácil de "
             "detectar. ±1 ya necesita un detector de textura como SPAM, que es mi caso. HUGO y WOW fueron los "
             "primeros adaptativos, y S-UNIWARD y HILL, de 2014, son hoy los de referencia: para detectarlos se "
             "necesitan detectores muy ricos, como SRM, o redes neuronales. En los estudios, HILL suele ser un "
             "poco más difícil de detectar que S-UNIWARD porque agrupa los cambios en zonas texturadas. Todos "
             "cambian a lo más 1 el brillo: lo que cambia es dónde. Yo uso ±1 a propósito, porque quiero aislar "
             "el efecto de la cámara con un caso simple; los adaptativos quedan como extensión.")

    # A4. Detectores
    s = nueva(prs, "A4. Los detectores: de contar pares a redes neuronales", PIE)
    det = [("χ² y RS", "1999 – 2001",
            "Miran el histograma: si los pares de brillos están \"demasiado parejos\", hay LSB. Sólo sirven contra "
            "LSB reemplazo.", "#f0efec", AZUL_OSCURO, TXT),
           ("SPAM", "2010 · mi detector",
            "Mide cómo cambia el brillo de un píxel al vecino en 8 direcciones (686 números por foto). Bueno "
            "contra ±1.", AZUL, "#ffffff", "#ffffff"),
           ("SRM + ensemble FLD", "2012",
            "≈ 34,000 medidas con decenas de filtros; decide con muchos clasificadores simples que votan. "
            "Estándar contra HILL y S-UNIWARD.", "#f0efec", AZUL_OSCURO, TXT),
           ("Redes neuronales", "2016 – 2019",
            "Xu-Net, Ye-Net, SRNet: aprenden los filtros solas. Las más precisas, pero piden miles de fotos y "
            "GPU.", "#f0efec", AZUL_OSCURO, TXT)]
    for i, (tit, anio, txt, fondo, ct, cx) in enumerate(det):
        x = 0.5 + i * 3.15
        k = tarjeta(s, x, 1.25, 2.85, 3.0, tit, anio, fondo=fondo, col_tit=ct, col_txt=NARANJA if fondo != AZUL else "#ffe2bf", tam=14)
        p = k.text_frame.add_paragraph(); p.text = txt; p.font.size = Pt(14); p.font.color.rgb = rgb(cx)
        p.space_before = Pt(8)
        if i < 3:
            flecha(s, x + 2.87, 2.55, w=0.26, h=0.4)
    tarjeta(s, 0.5, 4.5, 12.3, 1.65, "Lo que tienen en común (y por qué existe mi problema)",
            "Todos aprenden la \"textura fina\" de fotos limpias vs. fotos con mensaje. Si la cámara cambia, la textura "
            "cambia y el detector se confunde: el Cover Source Mismatch afecta a SPAM, a SRM y también a las redes "
            "neuronales. Por eso pruebo una corrección que no depende del detector: \"fotocopiar\" la foto.",
            fondo=FONDO_FRASE, tam=14)
    frase(s, "Mejores detectores no eliminan el problema de la cámara: sólo lo hacen más caro de corregir.", tam=16)
    notas(s, "Del lado del detector también hubo una evolución. χ² y RS, alrededor del 2000, cuentan pares en el "
             "histograma: funcionan sólo contra LSB reemplazo. SPAM, de 2010, mide cómo cambia el brillo de un "
             "píxel a su vecino en 8 direcciones, en 686 números: es el que uso, y funciona bien contra ±1. SRM, de "
             "2012, usa decenas de filtros y unas 34 mil medidas, y decide con un ensamble de clasificadores "
             "lineales simples; es el estándar contra HILL y S-UNIWARD. Desde 2016 las redes neuronales, como "
             "SRNet, aprenden los filtros solas y son las más precisas, pero necesitan muchas fotos y GPU. Lo "
             "importante: todos aprenden la textura fina, y por eso todos sufren cuando cambia la cámara. Ese es "
             "el problema que ataco.")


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

    fig_lsb_histograma(dir_fig); fig_adaptativo(dir_fig)
    prs, s, triangulo = abrir_plantilla()

    # 1. Portada (lámina 1 de la plantilla: fondo turquesa con el escudo al centro) -------------------
    texto(s, 0.8, 3.85, 11.7, 1.5,
          [("Un detector de mensajes ocultos que sólo conoce una cámara:", 28, True, "#ffffff"),
           ("¿podemos hacer que funcione con otras cámaras sin volver a entrenarlo?", 24, True, "#ffffff")],
          align=PP_ALIGN.CENTER)
    texto(s, 0.8, 5.3, 11.7, 0.8,
          [("Mitigación sin reentrenamiento del Cover Source Mismatch en estegoanálisis (Dresden, Kaggle)", 16, False, "#e2f3f1"),
           ("Experimentación Computacional · Módulo 3 · Entrega 1 · Noviembre 2026", 14, False, "#e2f3f1")],
          align=PP_ALIGN.CENTER)
    tl = s.shapes.add_textbox(Inches(2.2), Inches(6.2), Inches(8.9), Inches(0.5)).text_frame; tl.word_wrap = True
    for i, (et, url) in enumerate([("Dataset: ", "https://www.kaggle.com/datasets/micscodes/dresden-image-database"),
                                   ("Paper: ", "https://doi.org/10.1145/1774088.1774427")]):
        p = tl.paragraphs[0] if i == 0 else tl.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r0 = p.add_run(); r0.text = et; r0.font.bold = True; r0.font.color.rgb = rgb("#ffffff")
        r = p.add_run(); r.text = url; r.font.color.rgb = rgb("#ffffff")  # sin hipervínculo: el azul no contrasta
        for x in (r0, r):
            x.font.size = Pt(11)
    notas(s, "Buenos días. Les voy a contar un problema de seguridad con imágenes, pero lo explico sin "
             "suponer que saben de procesamiento de imágenes. La pregunta en una línea: tengo un detector "
             "que funciona muy bien con fotos de una cámara; ¿puedo hacer que funcione con otras cámaras sin "
             "volver a entrenarlo? Los datos son públicos, de Kaggle (Dresden Image Database).")

    # 2. ¿Qué es esconder un mensaje en una foto? ---------------------------------
    s = nueva(prs, "1. Esconder un mensaje dentro de una foto (esteganografía)", PIE)
    s.shapes.add_picture(str(dir_fig / "e1u_foto_secreta.png"), Inches(0.5), Inches(1.15), width=Inches(8.4))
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

    seccion_algoritmos(prs, triangulo, dir_fig)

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
    s.shapes.add_picture(str(dir_fig / "e1u_brecha_simple.png"), Inches(0.4), Inches(1.1), height=Inches(5.1))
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
    tf.paragraphs[0].font.color.rgb = rgb("#bfe6e1")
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
        for txt, tam, col in [(h_txt, 14, "#ffffff"), (prueba, 12, "#d6efec")]:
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
    s.shapes.add_picture(str(dir_fig / "e1u_antes_despues.png"), Inches(0.4), Inches(1.1), height=Inches(5.1))
    vinetas(s, [f"Promedio de las 9 cámaras: {ext.loc[0.1, 'ninguna']:.0f} % → {ext.loc[0.1, 'jpeg_q85']:.0f} % al \"fotocopiar\"",
                "Ayuda mucho donde el detector fallaba (Canon, Agfa DC-733s, Pentax)",
                "Pero cuesta un poco donde ya funcionaba (Nikon)",
                "La \"fotocopia tipo Kodak\" empeora la Fujifilm: H2 podría resultar falsa",
                f"Ojo: p = {h1['p']:.2f} → aún NO es significativo (sólo 3 repeticiones)"],
            x=8.5, y=1.2, w=4.6, h=5.0, tam=15)
    frase(s, "Parece que funciona, pero todavía no lo afirmo: falta la corrida completa con datos nuevos.")
    notas(s, "Ya tengo un piloto con datos reales y 3 repeticiones. Naranja es sin hacer nada, turquesa es después de "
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
    frase(s, "No cambio el detector: cambio lo que entra, y lo pruebo con reglas fijadas antes de ver los datos.",
          y=5.7, tam=18)
    notas(s, "En resumen: el detector entrenado con una cámara se equivoca con otras. Mi idea es traducir la foto "
             "antes de revisarla, sin reentrenar. Y lo pruebo con 9 cámaras, 3 hipótesis falsables y pruebas "
             "estadísticas fijadas de antemano.")

    # Cierre: lámina 'triángulo' de la plantilla, movida justo después del resumen ---------------------
    texto(triangulo, 6.3, 2.6, 6.5, 2.4,
          [("Gracias", 44, True, AZUL_OSCURO), ("¿Preguntas?", 30, False, AZUL),
           ("Experimentación Computacional · Módulo 3 · Entrega 1", 14, False, TXT2)])
    notas(triangulo, "Gracias, quedo atento a preguntas. Si preguntan por los algoritmos, volver a la sección A "
                     "(láminas A1–A4); si preguntan por un término, al glosario de respaldo.")
    mover_lamina(prs, triangulo, len(prs.slides._sldIdLst) - 1)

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

    s = nueva(prs, "Referencias · Sección A (algoritmos)", PIE)
    vinetas(s, ["Westfeld & Pfitzmann (1999). Attacks on steganographic systems. Information Hiding (χ²).",
                "Fridrich, Goljan & Du (2001). Reliable detection of LSB steganography in color and grayscale images. ACM MM&Sec (RS).",
                "Pevný, Filler & Bas (2010). Using high-dimensional image models to perform highly undetectable steganography. Information Hiding (HUGO).",
                "Filler, Judas & Fridrich (2011). Minimizing additive distortion in steganography using syndrome-trellis codes. IEEE TIFS 6(3) (STC).",
                "Fridrich & Kodovský (2012). Rich models for steganalysis of digital images. IEEE TIFS 7(3) (SRM).",
                "Holub & Fridrich (2012). Designing steganographic distortion using directional filters. IEEE WIFS (WOW).",
                "Holub, Fridrich & Denemark (2014). Universal distortion function for steganography in an arbitrary domain. EURASIP J. Inf. Security (S-UNIWARD).",
                "Li, Wang, Huang & Li (2014). A new cost function for spatial image steganography. IEEE ICIP (HILL).",
                "Xu, Wu & Shi (2016). Structural design of convolutional neural networks for steganalysis. IEEE SPL 23(5) (Xu-Net).",
                "Ye, Ni & Yi (2017). Deep learning hierarchical representations for image steganalysis. IEEE TIFS 12(11) (Ye-Net)."], tam=13)

    destino = RAIZ / "docs" / "presentaciones" / "Presentacion_Entrega1_Modulo3_USACH.pptx"
    prs.save(destino)
    print("Presentación:", destino)


if __name__ == "__main__":
    main()
