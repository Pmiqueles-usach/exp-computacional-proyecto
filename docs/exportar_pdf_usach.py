"""
Exporta un deck hecho con la plantilla institucional USACH a PDF con los fondos CORREGIDOS.

Problema: la portada y la lámina de cierre de la plantilla traen su fondo como imagen vectorial EMF,
que LibreOffice (y por tanto la exportación a PDF por línea de comandos) renderiza en BLANCO. En
PowerPoint se ven bien, pero el PDF queda con esas dos láminas sin fondo.

Solución: sobre una COPIA del .pptx (no se toca el original, que conserva los EMF para PowerPoint),
se reemplaza el fondo de la portada y del cierre por un relleno turquesa institucional sólido —que sí
renderiza—, se agrega un triángulo decorativo y se recolorea a blanco el texto del cierre (pensado para
fondo claro). Luego se convierte a PDF con LibreOffice headless.

Uso (desde la raíz del repositorio; requiere soffice/libreoffice instalado):
    python docs/exportar_pdf_usach.py docs/presentaciones/Presentacion_Entrega2_Modulo3_USACH.pptx
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.util import Inches

TURQUESA = "00877D"      # fondo institucional
AQUA = "198CCD"          # azul de las franjas (triángulo decorativo)


def fondo_solido(slide, color):
    cSld = slide._element.cSld
    for bg in cSld.findall(qn("p:bg")):
        cSld.remove(bg)
    xml = ('<p:bg xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           f'<p:bgPr><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>')
    cSld.insert(0, etree.fromstring(xml))


def triangulo_decor(slide, prs, color):
    """Triángulo rectángulo en la esquina inferior izquierda (eco del motivo de la plantilla)."""
    t = slide.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE, 0, prs.slide_height - Inches(2.4),
                               Inches(3.2), Inches(2.4))
    t.fill.solid(); t.fill.fore_color.rgb = RGBColor.from_string(color); t.line.fill.background()
    sp = t._element; parent = sp.getparent(); parent.remove(sp); parent.insert(2, sp)  # detrás del texto


def recolor_texto(slide, mapa):
    """Recolorea los runs según su tamaño en pt (mapa pt->hex, 'def' por defecto) para contraste sobre turquesa."""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                pt = int(r.font.size.pt) if r.font.size is not None else 18
                r.font.color.rgb = RGBColor.from_string(mapa.get(pt, mapa["def"]))


def main():
    src = Path(sys.argv[1])
    prs = Presentation(str(src))
    slides = list(prs.slides)
    for s in (slides[0], slides[-1]):               # portada y cierre
        fondo_solido(s, TURQUESA)
        triangulo_decor(s, prs, AQUA)
    recolor_texto(slides[-1], {44: "FFFFFF", 30: "FFE2BF", 14: "E2F3F1", "def": "FFFFFF"})

    with tempfile.TemporaryDirectory() as tmp:
        inter = Path(tmp) / (src.stem + "_pdfbuild.pptx")
        prs.save(str(inter))
        subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tmp}/profile",
                        "--convert-to", "pdf", "--outdir", str(src.parent), str(inter)],
                       check=True, timeout=200)
        (src.parent / (inter.stem + ".pdf")).rename(src.with_suffix(".pdf"))
    print("PDF:", src.with_suffix(".pdf"))


if __name__ == "__main__":
    main()
