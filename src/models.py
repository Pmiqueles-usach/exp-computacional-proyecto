"""
Detectores clásicos sobre características SPAM y métricas de evaluación.

- Ensemble FLD (Kodovský, Fridrich & Holub, IEEE TIFS 2012), versión compacta: L discriminantes
  lineales de Fisher sobre subespacios aleatorios y votación por mayoría. Implementado con
  álgebra matricial de numpy (broadcasting), sin bucles por muestra.
- Regresión logística regularizada (scikit-learn) como segundo detector de referencia.
- CORAL (Sun, Feng & Saenko, AAAI 2016) invertido: alinea las características de la cámara no
  vista con la covarianza de la fuente usando SOLO imágenes de prueba sin etiqueta, sin reentrenar
  (análogo clásico del AdaBN usado en la tesis).
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler


class EnsembleFLD:
    """Ensemble de FLD en subespacios aleatorios; decision_function = votos medios en [-1, 1]."""

    def __init__(self, n_learners=51, d_sub=200, reg=1e-3, seed=0):
        self.L, self.d_sub, self.reg, self.seed = n_learners, d_sub, reg, seed

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        d = X.shape[1]
        self.subs, self.w, self.b = [], [], []
        for _ in range(self.L):
            idx = rng.choice(d, min(self.d_sub, d), replace=False)
            Xc, Xs = X[y == 0][:, idx], X[y == 1][:, idx]
            mc, ms = Xc.mean(0), Xs.mean(0)
            Sw = np.cov(Xc, rowvar=False) + np.cov(Xs, rowvar=False)
            Sw += self.reg * np.trace(Sw) / len(idx) * np.eye(len(idx))
            w = np.linalg.solve(Sw, ms - mc)
            # Umbral: punto medio de las proyecciones de ambas clases (BACC en entrenamiento)
            b = -0.5 * (mc + ms) @ w
            self.subs.append(idx); self.w.append(w); self.b.append(b)
        return self

    def decision_function(self, X):
        votos = np.stack([np.sign(X[:, i] @ w + b) for i, w, b in zip(self.subs, self.w, self.b)], 1)
        return votos.mean(1)


def construir_detector(nombre, seed):
    if nombre == "fld":
        return EnsembleFLD(seed=seed)
    if nombre == "logreg":
        return LogisticRegression(C=1.0, max_iter=2000)
    raise ValueError(nombre)


class Pipeline:
    """Estandarización con estadísticas de la fuente + detector."""

    def __init__(self, detector="fld", seed=0):
        self.scaler = StandardScaler()
        self.clf = construir_detector(detector, seed)

    def fit(self, X, y):
        Z = self.scaler.fit_transform(X)
        self.raiz_fuente = _potencia_sim(np.cov(Z, rowvar=False) + np.eye(Z.shape[1]), 0.5)
        self.clf.fit(Z, y)
        return self

    def puntajes(self, X, coral=False):
        Z = self.scaler.transform(X)
        if coral:
            Z = alinear_coral(Z, self.raiz_fuente)
        return self.clf.decision_function(Z)


def _potencia_sim(C, a):
    """Potencia de una matriz simétrica definida positiva vía eigh (más rápido que scipy.linalg)."""
    w, V = np.linalg.eigh(C)
    return (V * np.clip(w, 1e-12, None) ** a) @ V.T


def alinear_coral(Zt, raiz_fuente, lam=1.0):
    """Blanquea las características objetivo (Ct + lam I)^-1/2 y las recolorea con (Cs + lam I)^1/2."""
    Ct = np.cov(Zt, rowvar=False) + lam * np.eye(Zt.shape[1])
    return (Zt - Zt.mean(0)) @ _potencia_sim(Ct, -0.5) @ raiz_fuente  # media fuente estandarizada = 0


def metricas(y, s):
    """BACC, FPR (falsas alarmas en portadoras), FNR y AUC con umbral 0 sobre el puntaje."""
    pred = (s > 0).astype(int)
    fpr = float(np.mean(pred[y == 0] == 1))
    fnr = float(np.mean(pred[y == 1] == 0))
    try:
        auc = float(roc_auc_score(y, s))
    except ValueError:
        auc = float("nan")
    return {"bacc": 1 - 0.5 * (fpr + fnr), "fpr": fpr, "fnr": fnr, "auc": auc}
