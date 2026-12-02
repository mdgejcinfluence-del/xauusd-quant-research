#!/usr/bin/env python3
"""MA-070 Phases A-C: inventaire des 85 entrees toujours manquees
(artefacts MA-061, aucun timestamp reconstruit) et discrimination
invisible (85) contre detectable (103) PARMI les entrees trader
— question distincte de MA-061 (qui comparait aux candidats).
Familles teste: temporel et sequencement (non testes pour cette
question), volatilite, structure (deja epuisee MA-050/061:
re-testee ici uniquement comme controle), combinaisons.
Split chronologique dev/test fourni par MA-061; AUC rejetee si
elle ne tient pas hors echantillon. Aucune information future."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_070'); O.mkdir(parents=True, exist_ok=True)
def auc(y, x):
    m = ~(pd.isna(x) | pd.isna(y))
    y, x = np.asarray(y)[m], np.asarray(x, dtype=float)[m]
    if len(np.unique(y)) < 2 or len(y) < 10: return np.nan
    r = pd.Series(x).rank().to_numpy(); n1, n0 = y.sum(), len(y) - y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
def main():
    S = pd.read_csv('docs/checkpoints/MA_061/seed_three_groups.csv', parse_dates=['entry_time'])
    B = pd.read_csv('docs/checkpoints/MA_058/trader003_baskets_normalized.csv')
    S = S.merge(B[['basket_id', 'n_positions', 'profit_net_usc', 'volume_total']], on='basket_id', how='left')
    S['invisible'] = (S.groupe == 'toujours_manque').astype(int)
    S['heure'] = S.entry_time.dt.hour; S['minute'] = S.entry_time.dt.minute
    S['jour_semaine'] = S.entry_time.dt.dayofweek; S['minute_du_jour'] = S.heure * 60 + S.minute
    S['session'] = np.where((S.heure >= 4) & (S.heure < 12), 'matin_serveur', np.where((S.heure >= 12) & (S.heure < 20), 'apres_midi_serveur', 'nuit_serveur'))
    # Phase A: inventaire des 85
    inv = S[S.invisible == 1][['basket_id', 'side', 'flow_id', 'entry_time', 'periode', 'n_positions', 'profit_net_usc',
        'range_15m', 'range_5m', 'dist_ema_oriente', 'ret15_oriente', 'minutes_depuis_panier_precedent_meme_flux', 'session']].copy()
    inv['donnees_avant_entree'] = 'features M1/tick HFM MA-061 (prix, volatilite, spread agrege)'
    inv['donnees_absentes'] = 'profondeur de marche; trades executes; flux d ordres; information exogene horodatee; sizing maitre'
    inv['confiance_identification'] = 'elevee (positions copiees verifiees MA-040/058); declencheur inconnu'
    inv.to_csv(O / 'MA070_INVISIBLE_ENTRY_INVENTORY.csv', index=False)
    print('inventaire 85:', inv.shape, '| BUY/SELL:', inv.side.value_counts().to_dict(), '| sessions:', inv.session.value_counts().to_dict())
    # Phase C: discrimination
    familles = {
        'temporel': ['heure', 'minute', 'jour_semaine', 'minute_du_jour'],
        'sequencement': ['minutes_depuis_panier_precedent_meme_flux', 'dist_dense_s'],
        'volatilite': ['range_5m', 'range_15m', 'bar_range'],
        'structure_controle_epuise': ['distance_to_ema_20', 'zscore_20', 'return_15m', 'acceleration_3m', 'bars_since_low_20', 'bars_since_high_20', 'close_location', 'dist_ema_oriente', 'ret5_oriente', 'ret15_oriente']}
    lignes = []
    for fam, cols in familles.items():
        for c in cols:
            lignes.append({'famille': fam, 'variable': c, 'auc_dev': round(auc(S[S.periode == 'dev'].invisible, S[S.periode == 'dev'][c]), 3),
                           'auc_test': round(auc(S[S.periode == 'test'].invisible, S[S.periode == 'test'][c]), 3),
                           'mediane_invisibles': round(S[S.invisible == 1][c].median(), 3), 'mediane_detectables': round(S[S.invisible == 0][c].median(), 3)})
        cols_ok = [c for c in cols if S[c].notna().sum() > 100]
        dev, test = S[S.periode == 'dev'].dropna(subset=cols_ok), S[S.periode == 'test'].dropna(subset=cols_ok)
        if len(dev) > 40 and len(test) > 20:
            mu, sd = dev[cols_ok].mean(), dev[cols_ok].std().replace(0, 1)
            m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[cols_ok] - mu) / sd, dev.invisible)
            lignes.append({'famille': fam, 'variable': 'MODELE_LOGISTIQUE_FAMILLE', 'auc_dev': round(auc(dev.invisible, m.predict_proba((dev[cols_ok] - mu) / sd)[:, 1]), 3),
                           'auc_test': round(auc(test.invisible, m.predict_proba((test[cols_ok] - mu) / sd)[:, 1]), 3), 'mediane_invisibles': '', 'mediane_detectables': ''})
    D = pd.DataFrame(lignes); D.to_csv(O / 'MA070_DISCRIMINATION_RESULTS.csv', index=False)
    print(D.to_string())
    # BUY/SELL separe sur les deux meilleures familles univariees test
    for cote in ['buy', 'sell']:
        s = S[S.side == cote]
        print(cote, 'n:', len(s), 'invisibles:', int(s.invisible.sum()), '| AUC test range_15m:', round(auc(s[s.periode == 'test'].invisible, s[s.periode == 'test'].range_15m), 3))
if __name__ == '__main__': main()
