"""
Inserción esteganográfica y normalizaciones de la imagen de prueba.

Regla del protocolo (igual que en la tesis): la normalización se aplica a la PORTADORA de la
cámara no vista y luego se inserta el mensaje. Convertir el stego destruiría el mensaje.
El conjunto de entrenamiento (Kodak) nunca se transforma: el detector no se reentrena.
"""
import io
import json
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

_TABLAS = json.loads((Path(__file__).with_name("tablas_q_camaras.json")).read_text())["camaras"]

# Condiciones de normalización de la imagen de prueba (nivel imagen).
# La condición "coral" actúa a nivel de características y se aplica en models.py.
CONDICIONES = ("ninguna", "jpeg_q95", "jpeg_q85", "jpeg_q75", "jpeg_tabla_kodak", "coral")


def semilla_imagen(nombre, seed):
    """Semilla determinista por (imagen, semilla de corrida): reproducible y distinta por imagen."""
    return (zlib.crc32(nombre.encode()) ^ (seed * 2654435761)) & 0xFFFFFFFF


def insertar_pm1(cover, tasa_cambio, rng):
    """
    Inserción ±1 no adaptativa (LSB matching): cada píxel cambia con probabilidad `tasa_cambio`
    en +1 o -1 equiprobable. Vectorizado con broadcasting de numpy; en 0 y 255 se fuerza el
    sentido que no satura. tasa_cambio β ≈ payload/2 bpp (β = 0.4 ≈ 0.8 bpp).
    """
    x = cover.astype(np.int16)
    cambia = rng.random(x.shape) < tasa_cambio
    signo = np.where(rng.random(x.shape) < 0.5, -1, 1).astype(np.int16)
    signo = np.where(x == 0, 1, np.where(x == 255, -1, signo))
    return (x + cambia * signo).astype(np.uint8)


def _jpeg(arr, **kw):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, "JPEG", **kw)
    buf.seek(0)
    return np.asarray(Image.open(buf).convert("L"), dtype=np.uint8)


def normalizar(cover, condicion):
    """Aplica la normalización a nivel imagen (sin cambio para 'ninguna' y 'coral')."""
    if condicion in ("ninguna", "coral"):
        return cover
    if condicion.startswith("jpeg_q"):
        return _jpeg(cover, quality=int(condicion[6:]), subsampling=0)
    if condicion.startswith("jpeg_tabla_"):
        tabla = _TABLAS[condicion[len("jpeg_tabla_"):]]["luminancia"]
        return _jpeg(cover, qtables=[tabla], subsampling=0)
    raise ValueError(f"Condición desconocida: {condicion}")
