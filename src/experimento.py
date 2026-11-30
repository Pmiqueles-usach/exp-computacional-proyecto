"""
Experimento completo: detector clásico entrenado en Kodak M1063 y evaluado, sin reentrenar, en
la cámara de control (Kodak, dispositivos no vistos) y en 9 modelos de cámara no vistos, bajo
cada condición de normalización de la imagen de prueba y cada tasa de inserción ±1.

La extracción de características (lectura -> normalización -> inserción -> SPAM) se paraleliza
con dask.bag; el núcleo SPAM es numba nogil, por lo que el planificador de hilos escala bien.

Uso (desde la raíz del repositorio):
    python -m src.experimento --quick            # piloto (pocas imágenes, 1 semilla)
    python -m src.experimento                    # completo -> results/metrics_summary.csv
"""
import argparse
import json
import time
from pathlib import Path

import dask.bag as db
import numpy as np
import pandas as pd

from . import data_loader as dl
from .features import spam686
from .models import Pipeline, metricas
from .transformaciones import CONDICIONES, insertar_pm1, normalizar, semilla_imagen

RAIZ = Path(__file__).resolve().parent.parent


def _caracteristicas(ruta, condicion, tasa, seed):
    """Vector SPAM de la portadora (tasa=None) o del stego, tras normalizar la portadora."""
    cover = normalizar(dl.leer_gris(ruta), condicion)
    if tasa is not None:
        rng = np.random.default_rng(semilla_imagen(Path(ruta).name, seed))
        cover = insertar_pm1(cover, tasa, rng)
    return spam686(cover)


def extraer(rutas, condicion="ninguna", tasa=None, seed=0, particiones=None):
    """Extrae características en paralelo (Dask). Devuelve matriz (n, 686)."""
    rutas = list(rutas)
    bag = db.from_sequence(rutas, npartitions=particiones or max(1, min(64, len(rutas) // 25)))
    filas = bag.map(_caracteristicas, condicion, tasa, seed).compute(scheduler=_planificador())
    return np.vstack(filas)


def _planificador():
    """Usa el Client de dask.distributed si hay uno activo (notebook); si no, hilos locales.
    dask.bag usa procesos por defecto, lo que obliga a serializar y recompilar numba en cada uno."""
    try:
        from dask.distributed import get_client
        return get_client()
    except (ImportError, ValueError):
        return "threads"


def correr(seeds, tasas, condiciones, detector="fld", n_train=1000, n_test_max=None, salida=None):
    df = dl.indice_imagenes()
    registros, cache_cover = [], {}
    for seed in seeds:
        train, dominios = dl.particion(df, seed, n_train=n_train, n_test_max=n_test_max)
        Xc_tr = extraer(train.ruta)
        for tasa in tasas:
            t0 = time.time()
            Xs_tr = extraer(train.ruta, tasa=tasa, seed=seed)
            X = np.vstack([Xc_tr, Xs_tr]); y = np.r_[np.zeros(len(Xc_tr)), np.ones(len(Xs_tr))]
            modelo = Pipeline(detector, seed).fit(X, y)
            for dom, dft in dominios.items():
                for cond in condiciones:
                    cond_img = "ninguna" if cond == "coral" else cond
                    clave = (dom, cond_img, tuple(dft.ruta))
                    if clave not in cache_cover:  # la portadora normalizada no depende de semilla ni tasa
                        cache_cover[clave] = extraer(dft.ruta, cond_img)
                    Xc = cache_cover[clave]
                    Xs = extraer(dft.ruta, cond_img, tasa, seed)
                    s = modelo.puntajes(np.vstack([Xc, Xs]), coral=(cond == "coral"))
                    m = metricas(np.r_[np.zeros(len(Xc)), np.ones(len(Xs))], s)
                    registros.append({"seed": seed, "tasa_cambio": tasa, "detector": detector,
                                      "dominio": dom, "condicion": cond, "n_test": len(dft), **m})
            print(f"seed={seed} tasa={tasa}: {time.time() - t0:.0f} s", flush=True)
    res = pd.DataFrame(registros)
    if salida:
        Path(salida).parent.mkdir(parents=True, exist_ok=True)
        res.to_csv(salida, index=False)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="piloto: 300 train, 60 por dominio, 1 semilla")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--seed-inicial", type=int, default=100,
                    help="semillas confirmatorias 100-109: distintas de las del piloto (0-2, 42)")
    ap.add_argument("--tasas", type=float, nargs="+", default=[0.4, 0.1, 0.05])
    ap.add_argument("--detector", default="fld", choices=["fld", "logreg"])
    ap.add_argument("--salida", default=None)
    a = ap.parse_args()
    if a.quick:
        cfg = dict(seeds=[42], n_train=300, n_test_max=60)
        salida = a.salida or RAIZ / "results" / "quick_metrics.csv"
    else:
        cfg = dict(seeds=list(range(a.seed_inicial, a.seed_inicial + a.seeds)), n_train=1000, n_test_max=None)
        salida = a.salida or RAIZ / "results" / "metrics_summary.csv"
    t0 = time.time()
    res = correr(tasas=a.tasas, condiciones=CONDICIONES, detector=a.detector, salida=salida, **cfg)
    json.dump({**{k: (v if not isinstance(v, range) else list(v)) for k, v in cfg.items()},
               "tasas": a.tasas, "detector": a.detector, "segundos": round(time.time() - t0)},
              open(Path(salida).with_suffix(".config.json"), "w"), indent=1)
    print(res.groupby(["tasa_cambio", "condicion"])["bacc"].mean().unstack().round(3))


if __name__ == "__main__":
    main()
