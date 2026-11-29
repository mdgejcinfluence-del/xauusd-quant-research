#!/usr/bin/env python3
"""MA-038: replay financier chronologique de REF-C (mars-septembre 2026).
Parametres documentes: contract size 1 (verifie par l arithmetique du
releve certifie), levier 1:200 (page HFM), lot min/pas 0,01 (hypothese
etiquetee), FX FCFA/USD en scenario hypothetique. Dimensionnement
proportionnel explicite: lot/position = equity_usd x 0,001 arrondi au
pas inferieur, plancher 0,01. Second calculateur independant en fin de
script (agregation vectorielle, ne partage que le fichier d entrees)."""
import json, pathlib, sys
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_038')
PANIERS = pd.read_csv(OUT / 'PANIERS_REF_C_PRIX.csv', parse_dates=['debut', 'fin'])
LEVIER = 200.0

def lot_proportionnel(equity_usd):
    brut = equity_usd * 0.001
    return max(0.01, np.floor(brut / 0.01) * 0.01)

def replay(capital_usd, mode, slippage_bp=0.0):
    P = PANIERS.sort_values('debut').reset_index(drop=True)
    balance = capital_usd; lignes = []; equity_min = capital_usd; marge_max = 0.0
    for _, b in P.iterrows():
        lot = 0.01 if mode == 'fixe' else lot_proportionnel(balance)
        volume = lot * b.n_positions
        marge = volume * b.prix_premier / LEVIER
        marge_max = max(marge_max, marge)
        flottant_pire = b.dd_bp / 10000 * b.prix_moyen * volume
        equity_min = min(equity_min, balance + min(flottant_pire, 0.0))
        couts = slippage_bp / 10000 * b.prix_moyen * volume
        pnl = b.pnl_bp / 10000 * b.prix_moyen * volume - couts
        realise = 0.0 if b.ouvert else pnl
        balance += realise
        if 'ruine' not in locals() and balance <= 0: ruine = str(b.debut)
        lignes.append({'debut': b.debut, 'fin': b.fin, 'mois': str(b.debut)[:7], 'lot_par_position': lot,
                       'n_positions': int(b.n_positions), 'volume_total': volume, 'marge_usd': marge,
                       'pnl_usd': pnl, 'realise_usd': realise, 'ouvert': int(b.ouvert),
                       'flottant_pire_usd': flottant_pire, 'balance_apres': balance})
    L = pd.DataFrame(lignes)
    return L, {'capital_initial_usd': capital_usd, 'balance_finale_usd': float(balance),
               'rendement_pct': float((balance / capital_usd - 1) * 100), 'equity_min_usd': float(equity_min),
               'drawdown_max_pct': float((1 - equity_min / capital_usd) * 100), 'marge_max_usd': float(marge_max),
               'latent_ouverts_usd': float(L[L.ouvert == 1].pnl_usd.sum()), 'ruine_simulee_le': (ruine if 'ruine' in dir() else None)}

def main():
    fx = 600.0  # HYPOTHESE etiquetee (sensibilite 550/650 dans le rapport)
    resultats = {}
    # scenario principal: 10 000 FCFA proportionnel, central puis stress
    for mode, slip, cle in (('proportionnel', 0.0, 'principal_10000fcfa'), ('proportionnel', 1.5, 'stress_10000fcfa'), ('fixe', 0.0, 'fixe_10000fcfa')):
        L, r = replay(10000 / fx, mode, slip)
        resultats[cle] = r
        if cle == 'principal_10000fcfa':
            L.to_csv(OUT / 'EVENT_BY_EVENT_LEDGER.csv', index=False)
            M = L[L.ouvert == 0].groupby('mois').realise_usd.agg(['sum', 'count'])
            mensuel = []
            cap = 10000 / fx
            for m, row in M.iterrows():
                mensuel.append({'mois': m, 'paniers_fermes': int(row['count']), 'profit_net_usd': round(row['sum'], 2),
                                'profit_net_fcfa': round(row['sum'] * fx), 'rendement_mois_pct_sur_capital_initial': round(row['sum'] / cap * 100, 2)})
            pd.DataFrame(mensuel).to_csv(OUT / 'MONTHLY_PERFORMANCE.csv', index=False)
    # scenarios de capital (proportionnel, central, FX 600 hypothetique)
    caps = []
    for fcfa in (10000, 25000, 50000, 100000, 250000, 500000):
        _, r = replay(fcfa / fx, 'proportionnel')
        caps.append({'capital_fcfa': fcfa, 'capital_usd_hypothese_fx600': round(fcfa / fx, 2), **{k: (round(v, 2) if isinstance(v, (int, float)) else v) for k, v in r.items() if k != 'capital_initial_usd'},
                     'gain_fcfa': round((r['balance_finale_usd'] - fcfa / fx) * fx)})
    pd.DataFrame(caps).to_csv(OUT / 'CAPITAL_SCENARIOS.csv', index=False)
    # second calculateur independant: agregation vectorielle directe
    P = PANIERS.copy()
    lots = np.maximum(0.01, np.floor((10000 / fx) * 0.001 / 0.01) * 0.01)  # lot initial seulement: controle d ordre de grandeur, pas le replay
    controle = float((P[P.ouvert == 0].pnl_bp / 10000 * P[P.ouvert == 0].prix_moyen * P[P.ouvert == 0].n_positions * 0.01).sum())
    resultats['controle_calculateur2_lot_fixe_001_usd'] = controle
    (OUT / 'FINANCIAL_SUMMARY.json').write_text(json.dumps(resultats, indent=1))
    print(json.dumps(resultats, indent=1))

if __name__ == '__main__':
    main()
