"""
Prototipo de la Entrega 4: normalización SEGÚN LA FUENTE (source-adaptive), sin reentrenar y sin etiquetas.

Motivación (hallazgo de la Entrega 3): normalizar todas las cámaras por igual sube el acierto EN PROMEDIO,
pero es heterogéneo — ayuda mucho donde hay brecha y estorba donde no la hay (las dos Nikon pierden 2-3 pp).
La idea del prototipo: decidir CÁMARA POR CÁMARA si conviene normalizar, usando una señal que NO mira las
etiquetas de prueba.

Señal no supervisada: la DISTANCIA entre las características SPAM de la cámara de prueba y las de la fuente
(Kodak de entrenamiento), en el espacio estandarizado por la fuente. Se calcula sobre el lote de prueba SIN
etiquetas (portadoras y stego mezclados): la inserción ±1 apenas mueve la distribución, así que la distancia
mide cuán "ajena" es la cámara. La etapa 3 de la tesis (Guided-SRNet) usa la misma intuición con AdaBN.

Umbral calibrado en la FUENTE (sin tocar el objetivo): el control Kodak (dispositivos 3-4, mismo modelo, otro
aparato) define la variación "sin brecha". Una cámara se normaliza solo si su distancia supera la del control
(por un factor de holgura). Así la regla no usa ninguna métrica del conjunto de prueba.

Política evaluada:  normalizar (JPEG Q85) si  d(cámara) > τ ;  dejar la imagen intacta ("ninguna") si no.
Se compara contra: nunca normalizar, siempre Q85, siempre CORAL y el oráculo (lo mejor por cámara, que SÍ
mira las etiquetas y por eso es solo una cota superior).
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from . import data_loader as dl
from .experimento import extraer
from .transformaciones import insertar_pm1, semilla_imagen

CONTROL = "Kodak M1063 (control)"


def _features_lote(dft, beta, seed):
    """Características del lote de prueba SIN etiquetas: portadoras + stego (β) mezclados, como llegan."""
    Xc = extraer(dft.ruta)                       # portadoras (sin normalizar)
    Xs = extraer(dft.ruta, tasa=beta, seed=seed)  # stego al payload de prueba
    return np.vstack([Xc, Xs])


def distancias_por_dominio(seed, beta=0.1, n_train=1000):
    """
    Distancia no supervisada de cada dominio a la fuente, en el espacio estandarizado por la fuente.
    Devuelve un DataFrame con la distancia de media (desplazamiento) y de covarianza (CORAL) por dominio,
    más la distancia del control Kodak (referencia de calibración).
    """
    df = dl.indice_imagenes()
    train, dominios = dl.particion(df, seed, n_train=n_train)
    Xsrc = extraer(train.ruta)                    # fuente: portadoras Kodak de entrenamiento
    sc = StandardScaler().fit(Xsrc)
    mu_src = sc.transform(Xsrc).mean(0)           # ≈ 0 por construcción, se deja explícito
    cov_src = np.cov(sc.transform(Xsrc), rowvar=False)
    filas = []
    for dom, dft in dominios.items():
        Z = sc.transform(_features_lote(dft, beta, seed))
        d_media = float(np.linalg.norm(Z.mean(0) - mu_src))               # desplazamiento de media (L2)
        d_cov = float(np.linalg.norm(np.cov(Z, rowvar=False) - cov_src))  # distancia CORAL (Frobenius)
        filas.append({"seed": seed, "dominio": dom, "d_media": d_media, "d_cov": d_cov,
                      "n": len(dft)})
    return pd.DataFrame(filas)


def tabla_distancias(seeds, beta=0.1, n_train=1000, salida=None):
    """Distancias de todos los dominios, promediadas sobre semillas (la señal es estable entre semillas)."""
    todas = pd.concat([distancias_por_dominio(s, beta, n_train) for s in seeds], ignore_index=True)
    media = todas.groupby("dominio", as_index=False)[["d_media", "d_cov"]].mean()
    if salida:
        media.to_csv(salida, index=False)
    return media, todas


def politica_adaptativa(dist, umbral, señal="d_media"):
    """Decisión por dominio: normalizar (True) si la distancia a la fuente supera el umbral."""
    return {row.dominio: bool(getattr(row, señal) > umbral) for row in dist.itertuples()}


def evaluar(res, dist, beta=0.1, holgura=1.0, señal="d_media", cond_norm="jpeg_q85"):
    """
    Compara políticas de normalización a β fijo, con la métrica por cámara promediada sobre semillas.

    - umbral τ = (distancia del control Kodak) × holgura  → calibrado solo en la fuente.
    - adaptativa: cada cámara usa `cond_norm` si su distancia > τ, si no "ninguna".
    - referencias: nunca normalizar, siempre `cond_norm`, siempre CORAL, y oráculo (máx. por cámara).
    """
    from .analisis import por_camara
    agg = por_camara(res)
    b = agg[(agg.tasa_cambio == beta)]
    tabla = b.pivot(index="dominio", columns="condicion", values="bacc")
    novistas = [d for d in tabla.index if d != CONTROL]

    tau = float(dist.loc[dist.dominio == CONTROL, señal].iloc[0]) * holgura
    decide = politica_adaptativa(dist, tau, señal)

    def bacc_politica(fn):
        return float(np.mean([fn(c, tabla.loc[c]) for c in novistas]))

    politicas = {
        "nunca_normalizar": bacc_politica(lambda c, fila: fila["ninguna"]),
        f"siempre_{cond_norm}": bacc_politica(lambda c, fila: fila[cond_norm]),
        "siempre_coral": bacc_politica(lambda c, fila: fila["coral"]),
        "adaptativa": bacc_politica(lambda c, fila: fila[cond_norm] if decide[c] else fila["ninguna"]),
        "oraculo": bacc_politica(lambda c, fila: max(fila["ninguna"], fila[cond_norm])),
    }
    # Detalle por cámara: distancia, decisión y BACC resultante de cada política
    det = dist[dist.dominio != CONTROL].set_index("dominio").copy()
    det["normaliza"] = [decide[c] for c in det.index]
    det["bacc_ninguna"] = [tabla.loc[c, "ninguna"] for c in det.index]
    det["bacc_norm"] = [tabla.loc[c, cond_norm] for c in det.index]
    det["bacc_adaptativa"] = [tabla.loc[c, cond_norm] if decide[c] else tabla.loc[c, "ninguna"]
                              for c in det.index]
    return {"tau": tau, "beta": beta, "señal": señal, "cond_norm": cond_norm,
            "politicas": politicas, "detalle": det.reset_index()}
