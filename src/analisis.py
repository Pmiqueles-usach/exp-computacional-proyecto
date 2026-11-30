"""
Análisis estadístico preregistrado de las hipótesis (ver docs/Propuesta_Entrega1.md).

Unidad confirmatoria: cámara no vista (n = 9), BACC promediada sobre semillas.
  H1  (β = 0.1)  BACC(jpeg_q85) > BACC(ninguna)                  Wilcoxon exacto, unilateral
  H2  (β = 0.1)  |BACC(jpeg_tabla_kodak) - BACC(jpeg_q85)| < 2 pp  TOST pareado (equivalencia)
  H3             Δ(jpeg_q85 - ninguna) crece con β (0.05 < 0.1 < 0.4)  Page, tendencia ordenada
Holm-Bonferroni sobre {H1, H2, H3}, α = 0.05.
Exploratorio: Friedman entre las 6 condiciones, comparaciones vs 'ninguna' con Holm, modelo mixto y
la relación entre la brecha inicial de cada cámara y la ganancia (Spearman): el piloto sugiere que la
normalización ayuda donde hay brecha y cuesta donde no la hay (motiva normalizar según la fuente).

Uso: python -m src.analisis results/metrics_summary.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd

from . import stats_tests as st

CONTROL = "Kodak M1063 (control)"
BETA_PRINCIPAL, MARGEN_H2 = 0.1, 0.02


def por_camara(res, detector=None):
    r = res if detector is None else res[res.detector == detector]
    return r.groupby(["tasa_cambio", "condicion", "dominio"], as_index=False)[["bacc", "fpr", "fnr", "auc"]].mean()


def analizar(res):
    agg = por_camara(res)
    ext = agg[agg.dominio != CONTROL]
    tabla = lambda beta: ext[ext.tasa_cambio == beta].pivot(index="dominio", columns="condicion", values="bacc")
    out = {}

    # Verificación de manipulación: ¿existe pérdida por CSM sin normalizar?
    base = agg[agg.condicion == "ninguna"]
    out["brecha_csm"] = {
        float(b): {"control": float(g[g.dominio == CONTROL].bacc.mean()),
                   "no_vistas_media": float(g[g.dominio != CONTROL].bacc.mean()),
                   "no_vistas_min": float(g[g.dominio != CONTROL].bacc.min())}
        for b, g in base.groupby("tasa_cambio")}

    t = tabla(BETA_PRINCIPAL)
    out["H1"] = st.wilcoxon_pareado(t["jpeg_q85"], t["ninguna"])
    out["H1"]["ic95_boot_delta"] = st.bootstrap_ic(t["jpeg_q85"] - t["ninguna"])
    out["H2"] = st.tost_pareado(t["jpeg_tabla_kodak"], t["jpeg_q85"], MARGEN_H2)

    betas = sorted(ext.tasa_cambio.unique())
    if len(betas) >= 3:
        deltas = pd.DataFrame({b: tabla(b)["jpeg_q85"] - tabla(b)["ninguna"] for b in betas})
        out["H3"] = st.page_tendencia(deltas[betas])
        out["H3"]["delta_medio_por_beta"] = deltas.mean().to_dict()

    out["holm"] = st.holm({h: out[h]["p"] for h in ("H1", "H2", "H3") if h in out})

    # Exploratorio
    out["friedman"] = st.friedman(t)
    out["vs_ninguna_holm"] = st.holm({c: st.wilcoxon_pareado(t[c], t["ninguna"])["p"]
                                      for c in t.columns if c != "ninguna"})
    brecha = t.loc[:, "ninguna"].rsub(out["brecha_csm"][BETA_PRINCIPAL]["control"])
    rho = st.stats.spearmanr(brecha, t["jpeg_q85"] - t["ninguna"])
    out["spearman_brecha_vs_ganancia"] = {"rho": float(rho.statistic), "p": float(rho.pvalue)}
    return out


def main():
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "results/metrics_summary.csv")
    out = analizar(pd.read_csv(ruta))
    destino = ruta.with_name(ruta.stem + "_pruebas.json")
    destino.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print(json.dumps({k: out[k] for k in ("brecha_csm", "H1", "H2", "H3", "holm", "spearman_brecha_vs_ganancia") if k in out},
                     indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
