#!/usr/bin/env python3
"""MA-071 Phase E: discrimination selon le protocole preenregistre
(spec 0d68288c). Aucune feature ajoutee; seuil Youden dev applique
au test; precision au taux de base reel (temoins + invisibles)."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_071')
FEAT = ['n_ticks', 'n_changements_mid', 'n_cotations_repetees', 'ticks_par_s', 'dt_median_s', 'dt_std_s', 'ratio_freq_30s',
        'spread_median', 'spread_max', 'spread_std', 'part_spread_sup_0_45', 'pente_mid_60s', 'pente_mid_10s', 'pente_mid_5s',
        'part_variations_positives', 'plus_longue_sequence_meme_sens', 'vol_micro_somme_abs_dmid']
def auc(y, x):
    y, x = np.asarray(y), np.asarray(x, dtype=float); r = pd.Series(x).rank().to_numpy()
    n1, n0 = y.sum(), len(y) - y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan
def modele(dev, test):
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, dev.y)
    return m.predict_proba((test[FEAT] - mu) / sd)[:, 1], m.predict_proba((dev[FEAT] - mu) / sd)[:, 1]
def youden(y, p):
    seuils = np.quantile(p, np.linspace(0.05, 0.95, 37)); best, bs = 0.5, -1
    for s in seuils:
        tp = ((p >= s) & (y == 1)).sum(); fn = ((p < s) & (y == 1)).sum(); fp = ((p >= s) & (y == 0)).sum(); tn = ((p < s) & (y == 0)).sum()
        v = tp / max(1, tp + fn) + tn / max(1, tn + fp)
        if v > bs: bs, best = v, s
    return best
def main():
    F = pd.read_csv(O / 'MA071_MICROSTRUCTURE_FEATURES.csv')
    F = F[F.exploitable].dropna(subset=FEAT).reset_index(drop=True)
    lignes = []
    def experience(nom, pos_label, neg_label, cote=None):
        D = F[F.label.isin([pos_label, neg_label])]
        if cote: D = D[(D.side == cote) | (D.label == 'temoin')]
        D = D.assign(y=(D.label == pos_label).astype(int))
        dev, test = D[D.periode == 'dev'], D[D.periode == 'test']
        p_test, p_dev = modele(dev.copy(), test.copy())
        a = auc(test.y, p_test)
        s = youden(dev.y.to_numpy(), p_dev)
        pred = p_test >= s
        tp = int((pred & (test.y == 1)).sum()); fp = int((pred & (test.y == 0)).sum()); fn = int((~pred & (test.y == 1)).sum())
        lignes.append({'experience': nom, 'n_dev': len(dev), 'n_test': len(test), 'positifs_test': int(test.y.sum()),
                       'auc_test': round(a, 3), 'precision_taux_base': round(tp / max(1, tp + fp), 3),
                       'rappel': round(tp / max(1, tp + fn), 3), 'alertes_test': int(pred.sum()),
                       'baseline_n_ticks_auc': round(auc(test.y, test.n_ticks), 3), 'baseline_spread_auc': round(auc(test.y, test.spread_median), 3)})
        print(lignes[-1], flush=True)
    experience('E1_invisibles_contre_detectables', 'invisible', 'detectable')
    experience('E2_invisibles_contre_temoins', 'invisible', 'temoin')
    experience('E3a_invisibles_BUY_contre_temoins', 'invisible', 'temoin', 'buy')
    experience('E3b_invisibles_SELL_contre_temoins', 'invisible', 'temoin', 'sell')
    R = pd.DataFrame(lignes); R.to_csv(O / 'MA071_DISCRIMINATION_RESULTS.csv', index=False)
    # univariate pour l'analyse d'echec
    D = F[F.label.isin(['invisible', 'temoin'])].assign(y=lambda d: (d.label == 'invisible').astype(int))
    uni = pd.DataFrame([{'variable': c, 'auc_dev': round(auc(D[D.periode == 'dev'].y, D[D.periode == 'dev'][c]), 3),
                         'auc_test': round(auc(D[D.periode == 'test'].y, D[D.periode == 'test'][c]), 3)} for c in FEAT])
    uni.to_csv(O / 'univariate_temoins.csv', index=False); print(uni.to_string())
    bs = R[R.experience.str.startswith('E3')][['experience', 'auc_test', 'precision_taux_base', 'rappel', 'alertes_test']]
    bs.to_csv(O / 'MA071_BUY_SELL_STABILITY.csv', index=False)
if __name__ == '__main__': main()
