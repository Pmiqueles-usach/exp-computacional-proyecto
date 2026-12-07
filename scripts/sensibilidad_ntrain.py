"""
Entrega 4 · Robustez: sensibilidad al tamaño del conjunto de entrenamiento (n_train).

¿Cuánta portadora Kodak necesita el detector para que la brecha CSM y la ganancia por normalizar se
estabilicen? Corre el pipeline a β = 0.1 con n_train ∈ {250, 500, 1000} (pocas condiciones para acotar el
costo: solo "ninguna" y JPEG Q85) y guarda un CSV con la BACC media de las 9 cámaras no vistas por tamaño.

Uso (desde la raíz del repositorio):
    python scripts/sensibilidad_ntrain.py
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.experimento import correr  # noqa: E402

SEEDS = list(range(100, 105))          # 5 semillas (submuestra de las confirmatorias)
TAMANOS = [250, 500, 1000]
CONDICIONES = ("ninguna", "jpeg_q85")  # basta para la brecha y la ganancia
SALIDA = RAIZ / "results" / "sensibilidad_ntrain.csv"


def main():
    partes = []
    for n in TAMANOS:
        res = correr(seeds=SEEDS, tasas=[0.1], condiciones=CONDICIONES, n_train=n)
        res["n_train"] = n
        partes.append(res)
        print(f"n_train={n} listo", flush=True)
    todo = pd.concat(partes, ignore_index=True)
    todo.to_csv(SALIDA, index=False)
    print("guardado", SALIDA, todo.shape)


if __name__ == "__main__":
    main()
