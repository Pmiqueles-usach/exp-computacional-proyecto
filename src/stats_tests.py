"""
Pruebas estadísticas del diseño.

Unidad de análisis confirmatoria: la cámara no vista (n = 9), con la métrica promediada sobre
semillas (las semillas dentro de una cámara no son independientes). Las semillas se usan en el
análisis secundario con modelo mixto (cámara como efecto aleatorio).
"""
import numpy as np
import pandas as pd
from scipy import stats


def wilcoxon_pareado(a, b, alternativa="greater"):
    """Wilcoxon de rangos con signo pareado (exacto si n <= 25) para H: a > b. Incluye efecto r."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    res = stats.wilcoxon(d, alternative=alternativa, method="exact" if len(d) <= 25 else "auto")
    # Correlación biserial de rangos (efecto) = (W+ - W-) / suma total de rangos
    r = stats.rankdata(np.abs(d[d != 0]))
    w_pos, w_neg = r[d[d != 0] > 0].sum(), r[d[d != 0] < 0].sum()
    efecto = (w_pos - w_neg) / r.sum() if r.sum() else 0.0
    return {"n": len(d), "mediana_delta": float(np.median(d)), "media_delta": float(d.mean()),
            "W": float(res.statistic), "p": float(res.pvalue), "r_biserial": float(efecto)}


def t_pareado(a, b, alternativa="greater"):
    """t de Student pareado con d de Cohen (dz) e IC 95 % de la diferencia media."""
    d = np.asarray(a, float) - np.asarray(b, float)
    res = stats.ttest_rel(a, b, alternative=alternativa)
    ic = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
    return {"t": float(res.statistic), "p": float(res.pvalue), "dz": float(d.mean() / d.std(ddof=1)),
            "ic95": (float(ic[0]), float(ic[1]))}


def tost_pareado(a, b, margen):
    """Equivalencia (TOST, t pareado): H1 |media(a-b)| < margen. p = max de las dos pruebas."""
    d = np.asarray(a, float) - np.asarray(b, float)
    p_inf = stats.ttest_1samp(d, -margen, alternative="greater").pvalue
    p_sup = stats.ttest_1samp(d, margen, alternative="less").pvalue
    return {"media_delta": float(d.mean()), "margen": margen, "p": float(max(p_inf, p_sup))}


def friedman(tabla):
    """Friedman sobre una tabla bloques (filas = cámaras) x tratamientos (columnas)."""
    res = stats.friedmanchisquare(*[tabla[c].values for c in tabla.columns])
    n, k = tabla.shape
    kendall_w = res.statistic / (n * (k - 1))
    return {"chi2": float(res.statistic), "p": float(res.pvalue), "W_kendall": float(kendall_w),
            "rangos_medios": tabla.rank(axis=1).mean().to_dict()}


def page_tendencia(tabla):
    """Prueba de tendencia ordenada de Page (columnas en el orden de la hipótesis creciente)."""
    res = stats.page_trend_test(tabla.values)
    return {"L": float(res.statistic), "p": float(res.pvalue)}


def holm(pvalores):
    """Corrección de Holm-Bonferroni para un dict nombre -> p. Devuelve p ajustados."""
    items = sorted(pvalores.items(), key=lambda kv: kv[1])
    m, ajust, acumulado = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        acumulado = max(acumulado, min(1.0, (m - i) * p))
        ajust[k] = acumulado
    return ajust


def bootstrap_ic(x, n=10000, seed=0, alfa=0.05):
    """IC percentil bootstrap de la media."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    medias = rng.choice(x, (n, len(x)), replace=True).mean(1)  # broadcasting: n remuestras a la vez
    return float(np.quantile(medias, alfa / 2)), float(np.quantile(medias, 1 - alfa / 2))


def modelo_mixto(df, respuesta="bacc", fijo="C(condicion)", grupo="dominio"):
    """Modelo lineal mixto (statsmodels): respuesta ~ condición, intercepto aleatorio por cámara."""
    import statsmodels.formula.api as smf
    return smf.mixedlm(f"{respuesta} ~ {fijo}", df, groups=df[grupo]).fit()
