"""
Genera el subconjunto liviano del proyecto a partir del Dresden Image Database de Kaggle.

Fuente: https://www.kaggle.com/datasets/micscodes/dresden-image-database (JPEG originales).
Proceso (idéntico al de la tesis): escala de grises (PIL 'L') y reescalado LANCZOS a 256x256,
sólo para los 10 modelos de cámara del protocolo. Salida: data/raw/Cover/*.png y un ZIP para
publicar con enlace público (Google Drive) y descargar con gdown en Colab.

Uso:
    python scripts/prepare_subset.py --origen /ruta/a/dresden_jpeg      # carpeta local
    python scripts/prepare_subset.py --kaggle                            # vía kagglehub (requiere token)
"""
import argparse
import shutil
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.data_loader import CAMARAS  # noqa: E402

TAMANO = (256, 256)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--origen", type=Path)
    g.add_argument("--kaggle", action="store_true")
    ap.add_argument("--destino", type=Path, default=RAIZ / "data" / "raw")
    a = ap.parse_args()

    origen = a.origen
    if a.kaggle:
        import kagglehub
        origen = Path(kagglehub.dataset_download("micscodes/dresden-image-database"))

    salida = a.destino / "Cover"
    salida.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in sorted(origen.rglob("*")):
        if p.suffix.lower() not in (".jpg", ".jpeg"):
            continue
        # Nombre Dresden: <Marca>_<Modelo>_<dispositivo>_<indice>.JPG
        if not any(p.stem.startswith(c + "_") for c in CAMARAS):
            continue
        img = Image.open(p).convert("L").resize(TAMANO, Image.Resampling.LANCZOS)
        img.save(salida / f"{p.stem}.png", "PNG")
        n += 1
    print(f"{n} portadoras en {salida}")
    zip_base = a.destino / "dresden_subset"
    shutil.make_archive(str(zip_base), "zip", a.destino, "Cover")
    print(f"ZIP para publicar: {zip_base}.zip")


if __name__ == "__main__":
    main()
