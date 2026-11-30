"""
Cargador reproducible del subconjunto Dresden usado en el proyecto.

Origen de los datos
-------------------
Dresden Image Database (Gloe & Böhme, 2010), versión publicada en Kaggle:
https://www.kaggle.com/datasets/micscodes/dresden-image-database (~50 GB, JPEG originales).

Para que el notebook corra con "Run All" desde cualquier cuenta, se usa un subconjunto
preprocesado y liviano (~120 MB): 5,167 portadoras en escala de grises, 256x256 (LANCZOS),
de 10 modelos de cámara. Se genera con `scripts/prepare_subset.py` a partir de los JPEG
de Kaggle y se publica como ZIP con enlace público (Google Drive, descargado con gdown).

Nombre de cada archivo: <Make_Model>_<ModeloDresden>_<dispositivo>_<indice>.png
"""
import os
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

# ID público del ZIP en Google Drive (subconjunto Dresden, 5,167 portadoras 256x256)
DRIVE_FILE_ID = os.environ.get("DRESDEN_SUBSET_ID", "1dUuAzPiKZKucow3d1DbZfS0VBevqpkaf")
RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS = RAIZ / "data" / "raw"
DIR_COVERS = DIR_DATOS / "Cover"

# Modelo de cámara Dresden -> etiqueta corta usada en tablas y gráficos
CAMARAS = {
    "Kodak_M1063": "Kodak M1063",
    "FujiFilm_FinePixJ50": "Fujifilm J50",
    "Nikon_D70": "Nikon D70",
    "Nikon_D70s": "Nikon D70s",
    "Canon_Ixus55": "Canon Ixus55",
    "Agfa_DC-733s": "Agfa DC-733s",
    "Agfa_DC-504": "Agfa DC-504",
    "Agfa_Sensor530s": "Agfa Sensor530s",
    "Agfa_Sensor505-x": "Agfa Sensor505-x",
    "Pentax_OptioW60": "Pentax W60",
}
CAMARA_FUENTE = "Kodak_M1063"
DISPOSITIVOS_TRAIN = (0, 1, 2)   # unidades Kodak para entrenar
DISPOSITIVOS_CONTROL = (3, 4)    # unidades Kodak no vistas: control sin cambio de modelo

_PATRON = re.compile(r"^(?P<prefijo>.+)_(?P<disp>\d+)_(?P<idx>\d+)$")


def descargar_subconjunto(destino=DIR_DATOS, file_id=DRIVE_FILE_ID):
    """Descarga y descomprime el ZIP público del subconjunto si aún no existe."""
    if (destino / "Cover").exists() and any((destino / "Cover").iterdir()):
        return destino / "Cover"
    destino.mkdir(parents=True, exist_ok=True)
    zip_path = destino / "dresden_subset.zip"
    if not zip_path.exists():
        if file_id.startswith("TU_"):
            raise RuntimeError("Configure DRIVE_FILE_ID (o DRESDEN_SUBSET_ID) con el ID público del ZIP.")
        import gdown  # disponible en Colab; instalar con pip si falta
        gdown.download(id=file_id, output=str(zip_path), quiet=False)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(destino)
    return destino / "Cover"


def parse_nombre(stem):
    """Devuelve (camara, dispositivo, indice) desde el nombre del archivo, o None si no aplica."""
    m = _PATRON.match(stem)
    if not m:
        return None
    prefijo = m["prefijo"]
    # El identificador Dresden es la parte final del prefijo; se elige la coincidencia más larga
    camara = max((c for c in CAMARAS if prefijo.endswith("_" + c) or prefijo == c), key=len, default=None)
    if camara is None:
        return None
    return camara, int(m["disp"]), int(m["idx"])


def indice_imagenes(dir_covers=None):
    """Tabla con una fila por portadora: ruta, cámara, dispositivo e índice."""
    dir_covers = Path(dir_covers) if dir_covers else (DIR_COVERS if DIR_COVERS.exists() else descargar_subconjunto())
    filas = []
    for p in sorted(dir_covers.glob("*.png")):
        info = parse_nombre(p.stem)
        if info:
            filas.append({"ruta": str(p), "camara": info[0], "dispositivo": info[1], "indice": info[2]})
    df = pd.DataFrame(filas)
    if df.empty:
        raise RuntimeError(f"No se encontraron portadoras en {dir_covers}")
    return df


def particion(df, seed, n_train=1000, n_test_max=None):
    """
    Partición del protocolo:
      train   : n_train portadoras Kodak de los dispositivos 0-2 (muestreo con la semilla)
      control : Kodak dispositivos 3-4 (mismo modelo, dispositivo no visto)
      test    : cada uno de los otros 9 modelos de cámara (no vistos)
    Devuelve (df_train, dict dominio -> df_test).
    """
    rng = np.random.default_rng(seed)
    kod = df[df.camara == CAMARA_FUENTE]
    pool = kod[kod.dispositivo.isin(DISPOSITIVOS_TRAIN)]
    n = min(n_train, len(pool))
    train = pool.iloc[rng.choice(len(pool), n, replace=False)]
    dominios = {"Kodak M1063 (control)": kod[kod.dispositivo.isin(DISPOSITIVOS_CONTROL)]}
    for cam, etiqueta in CAMARAS.items():
        if cam != CAMARA_FUENTE:
            dominios[etiqueta] = df[df.camara == cam]
    if n_test_max:
        dominios = {k: v.iloc[rng.permutation(len(v))[:n_test_max]] if len(v) > n_test_max else v
                    for k, v in dominios.items()}
    return train.reset_index(drop=True), {k: v.reset_index(drop=True) for k, v in dominios.items()}


def leer_gris(ruta):
    """Lee una portadora como arreglo uint8 2D."""
    return np.asarray(Image.open(ruta).convert("L"), dtype=np.uint8)
