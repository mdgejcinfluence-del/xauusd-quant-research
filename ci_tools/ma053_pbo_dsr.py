#!/usr/bin/env python3
"""MA-053 Composant F: PBO/DSR minimaux (implementations de reference,
a utiliser sur des series de rendements par configuration).
DSR: Deflated Sharpe Ratio (Bailey & Lopez de Prado) avec nombre
d'essais N explicite. PBO: probabilite que le meilleur en echantillon
soit sous la mediane hors echantillon, par blocs combinatoires."""
import itertools
import numpy as np
from scipy import stats

def sharpe(rendements):
    r = np.asarray(rendements, dtype=float)
    return float(r.mean() / r.std(ddof=1) * np.sqrt(len(r))) if len(r) > 2 and r.std(ddof=1) > 0 else 0.0

def deflated_sharpe_ratio(rendements, n_essais: int):
    r = np.asarray(rendements, dtype=float); T = len(r)
    if T < 10 or r.std(ddof=1) == 0: return {'dsr': None, 'raison': 'serie trop courte'}
    sr = r.mean() / r.std(ddof=1)
    g3 = float(stats.skew(r)); g4 = float(stats.kurtosis(r, fisher=False))
    em = 0.5772156649
    sr_bench = np.sqrt(np.var(r, ddof=1)) * ((1 - em) * stats.norm.ppf(1 - 1 / max(n_essais, 2)) + em * stats.norm.ppf(1 - 1 / (max(n_essais, 2) * np.e))) / r.std(ddof=1) if n_essais > 1 else 0.0
    denominateur = np.sqrt(max(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2, 1e-12))
    dsr = float(stats.norm.cdf((sr - sr_bench / np.sqrt(T) * np.sqrt(T)) * np.sqrt(T - 1) / denominateur)) if n_essais > 1 else float(stats.norm.cdf(sr * np.sqrt(T - 1) / denominateur))
    return {'dsr': dsr, 'sharpe_non_annuel': float(sr * np.sqrt(T)), 'n_essais': n_essais, 'T': T}

def probability_of_backtest_overfitting(matrice_rendements, n_blocs=6):
    """matrice: (T, N configs). Blocs chronologiques en paires IS/OOS."""
    M = np.asarray(matrice_rendements, dtype=float); T, N = M.shape
    if T < n_blocs * 2 or N < 2: return {'pbo': None, 'raison': 'matrice insuffisante'}
    blocs = np.array_split(np.arange(T), n_blocs); logits = []
    for is_blocs in itertools.combinations(range(n_blocs), n_blocs // 2):
        oos_blocs = [b for b in range(n_blocs) if b not in is_blocs]
        is_idx = np.concatenate([blocs[b] for b in is_blocs]); oos_idx = np.concatenate([blocs[b] for b in oos_blocs])
        perf_is = np.array([sharpe(M[is_idx, j]) for j in range(N)]); perf_oos = np.array([sharpe(M[oos_idx, j]) for j in range(N)])
        meilleur = int(np.argmax(perf_is)); rang = float((perf_oos < perf_oos[meilleur]).mean())
        logits.append(np.log(rang / (1 - rang)) if 0 < rang < 1 else (5.0 if rang >= 1 else -5.0))
    return {'pbo': float((np.array(logits) < 0).mean()), 'combinaisons': len(logits)}
