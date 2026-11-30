"""
Características SPAM de segundo orden (Pevný, Bas & Fridrich, IEEE TIFS 2010), T = 3, 686-D.

Para cada una de 8 direcciones se calculan las diferencias entre píxeles vecinos, se truncan a
[-T, T] y se estima la matriz de transición de Markov de 2º orden P(D_{i+2} | D_{i+1}, D_i)
(7^3 = 343 celdas). Se promedian las 4 direcciones horizontales/verticales y las 4 diagonales:
2 x 343 = 686 características. El núcleo está compilado con numba (nogil: permite paralelismo real con hilos de Dask).
"""
import numpy as np
from numba import njit

T = 3
K = 2 * T + 1  # 7 valores posibles por diferencia


@njit(cache=True, nogil=True)
def _transicion(img, dy, dx):
    """Matriz de transición 2º orden para la dirección (dy, dx), normalizada por condición."""
    h, w = img.shape
    cuenta = np.zeros((K, K, K), dtype=np.float64)
    for y in range(h):
        for x in range(w):
            y3, x3 = y + 3 * dy, x + 3 * dx
            if y3 < 0 or y3 >= h or x3 < 0 or x3 >= w:
                continue
            p0 = np.int32(img[y, x])
            p1 = np.int32(img[y + dy, x + dx])
            p2 = np.int32(img[y + 2 * dy, x + 2 * dx])
            p3 = np.int32(img[y3, x3])
            d0 = min(max(p0 - p1, -T), T) + T
            d1 = min(max(p1 - p2, -T), T) + T
            d2 = min(max(p2 - p3, -T), T) + T
            cuenta[d0, d1, d2] += 1.0
    # Normalización condicional P(d2 | d0, d1)
    for a in range(K):
        for b in range(K):
            s = 0.0
            for c in range(K):
                s += cuenta[a, b, c]
            if s > 0:
                for c in range(K):
                    cuenta[a, b, c] /= s
    return cuenta


@njit(cache=True, nogil=True)
def spam686(img):
    """Vector SPAM 686-D de una imagen uint8 2D."""
    hv = np.zeros((K, K, K))
    dg = np.zeros((K, K, K))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        hv += _transicion(img, dy, dx)
    for dy, dx in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        dg += _transicion(img, dy, dx)
    return np.concatenate(((hv / 4.0).ravel(), (dg / 4.0).ravel()))
