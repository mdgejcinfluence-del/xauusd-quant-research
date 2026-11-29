#!/usr/bin/env python3
"""MA-039: evaluation financiere des variantes (metrique principale =
esperance nette en USD par panier, a lot unitaire documente 0,01 par
unite de facteur). Familles C (dimensionnements) appliquees au replay
chronologique. Stress slippage 1,5bp/position predefini seq614."""
import json, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_039')
LOT_U = 0.01; LEVIER = 200.0; FX_HYP = 600.0  # hypothese etiquetee

def pnl_usd(pnl_bp, prix_moyen, volume_lots):
    return pnl_bp / 10000.0 * prix_moyen * volume_lots

def lot_proportionnel(equity, ratio=0.001, plafond=None):
    lot = max(LOT_U, np.floor(equity * ratio / LOT_U) * LOT_U)
    return min(lot, plafond) if plafond else lot

def charger(nom):
    P = pd.read_csv(OUT / f'PANIERS_{nom}.csv', parse_dates=['debut', 'fin'])
    P['volume_ref'] = LOT_U * P.facteur_volume_total
    P['pnl_central'] = pnl_usd(P.pnl_bp, P.prix_moyen, P.volume_ref)
    P['cout_stress'] = 1.5 / 10000.0 * P.prix_moyen * LOT_U * P.n_positions
    P['pnl_stress'] = P.pnl_central - P.cout_stress
    P['flottant_pire_usd'] = pnl_usd(P.dd_bp, P.prix_moyen, P.volume_ref)
    return P.sort_values('debut')

def metriques(P, a, b):
    X = P[(P.debut >= a) & (P.debut < b)]; F = X[X.ouvert == 0]
    if len(F) == 0: return {'paniers': int(len(X)), 'fermes': 0}
    g = F[F.pnl_central > 0].pnl_central.sum(); p = F[F.pnl_central < 0].pnl_central.sum()
    return {'paniers': int(len(X)), 'fermes': int(len(F)), 'ouverts_latents': int(len(X) - len(F)),
            'net_usd_central': round(float(F.pnl_central.sum()), 2),
            'net_usd_stress_slippage': round(float(F.pnl_stress.sum()), 2),
            'esperance_usd_par_panier': round(float(F.pnl_central.mean()), 4),
            'esperance_stress_usd': round(float(F.pnl_stress.mean()), 4),
            'profit_factor': round(float(g / -p), 3) if p < 0 else None,
            'taux_reussite_pct': round(float((F.pnl_central > 0).mean() * 100), 1),
            'gain_moyen_usd': round(float(F[F.pnl_central > 0].pnl_central.mean() or 0), 3),
            'perte_moyenne_usd': round(float(F[F.pnl_central < 0].pnl_central.mean() or 0), 3),
            'pire_flottant_usd_ref': round(float(X.flottant_pire_usd.min()), 2),
            'volume_max_lots_ref': round(float(X.volume_ref.max()), 3),
            'latent_ouverts_usd': round(float(X[X.ouvert == 1].pnl_central.sum()), 2),
            'pnl_bp_secondaire': round(float(X.pnl_bp.sum()), 1)}

def replay(P, capital, mode, cap_max_pos=5):
    bal = capital; eq_min = capital; marge_max = 0.0; ruine = None; cum = capital; pic = capital; ddmax = 0.0
    for _, b in P.iterrows():
        if ruine: break
        if mode == 'fixe': lot = LOT_U
        elif mode == 'proportionnel': lot = lot_proportionnel(bal)
        elif mode == 'proportionnel_plafonne': lot = lot_proportionnel(bal, plafond=0.05)
        elif mode == 'risque2pct':
            lot_brut = 0.02 * bal / (0.006 * b.prix_premier * cap_max_pos)
            lot = min(0.05, max(LOT_U, np.floor(lot_brut / LOT_U) * LOT_U))
        vol = lot * b.facteur_volume_total
        marge_max = max(marge_max, vol * b.prix_premier / LEVIER)
        eq_min = min(eq_min, bal + min(pnl_usd(b.dd_bp, b.prix_moyen, vol), 0.0))
        if b.ouvert == 0: bal += pnl_usd(b.pnl_bp, b.prix_moyen, vol)
        pic = max(pic, bal); ddmax = max(ddmax, pic - bal)
        if bal <= 0: ruine = str(b.debut)
    return {'capital_initial_usd': round(capital, 2), 'balance_finale_usd': round(float(bal), 2),
            'rendement_pct': round(float((bal / capital - 1) * 100), 1), 'equity_min_usd': round(float(eq_min), 2),
            'drawdown_max_usd_sur_balance': round(float(ddmax), 2), 'marge_max_usd': round(float(marge_max), 2),
            'ruine_simulee_le': ruine}

def main():
    noms = [p.stem.replace('PANIERS_', '') for p in sorted(OUT.glob('PANIERS_*.csv'))]
    resume, mensuel = {}, []
    for nom in noms:
        P = charger(nom)
        cap = 8 if 'CAP8' in nom else 5
        resume[nom] = {
            'decouverte_jan_juin': metriques(P, '2026-01-01', '2026-07-01'),
            'validation_juil_sept': metriques(P, '2026-07-01', '2026-10-01'),
            'mars_sept_controle': metriques(P, '2026-03-01', '2026-10-01'),
            'sizing_mars_sept_capital_10000fcfa': {m: replay(P[(P.debut >= '2026-03-01')], 10000 / FX_HYP, m, cap)
                                                  for m in ('fixe', 'proportionnel', 'proportionnel_plafonne', 'risque2pct')}}
        M = P[(P.ouvert == 0)].copy(); M['mois'] = M.debut.dt.strftime('%Y-%m')
        for mois, g in M.groupby('mois'):
            mensuel.append({'variante': nom, 'mois': mois, 'net_usd': round(float(g.pnl_central.sum()), 2),
                            'esperance_usd': round(float(g.pnl_central.mean()), 4)})
    pd.DataFrame(mensuel).to_csv(OUT / 'MONTHLY_FINANCIAL.csv', index=False)
    caps = []
    for nom in noms:
        P = charger(nom); cap = 8 if 'CAP8' in nom else 5
        for fcfa in (10000, 25000, 50000, 100000, 250000, 500000):
            r = replay(P[P.debut >= '2026-03-01'], fcfa / FX_HYP, 'proportionnel', cap)
            caps.append({'variante': nom, 'capital_fcfa_hyp_fx600': fcfa, **r})
    pd.DataFrame(caps).to_csv(OUT / 'CAPITAL_SCENARIOS_FINANCIAL.csv', index=False)
    (OUT / 'FINANCIAL_EVALUATION.json').write_text(json.dumps(resume, indent=1))
    for n, r in resume.items():
        print(n, 'valid esperance', r['validation_juil_sept'].get('esperance_usd_par_panier'),
              'net', r['validation_juil_sept'].get('net_usd_central'),
              '| mars-sept esperance', r['mars_sept_controle'].get('esperance_usd_par_panier'), flush=True)

if __name__ == '__main__':
    main()
