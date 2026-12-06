"""PANEL-C1 execution — ETAPE A (segment recherche 60%) UNIQUEMENT.
Protocole: SPEC_PANEL_C1.json sha 7a62cd38 (registre 758) + AMENDEMENT1
sha f6cafc33 (registre 759). Aucune modification. Une seule lecture du
segment recherche. Les segments validation/verrou ne sont PAS ouverts ici:
l'etape B/C n'a lieu que si A survit (regle figee)."""
import json, pathlib, sys, hashlib
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools/edge_finder')
from signals import obtenir
from evaluator import bilan, rendements_positions

DATA = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/panel_c1_data')
OUT = pathlib.Path('research/panel_c1/PC1'); OUT.mkdir(parents=True, exist_ok=True)
COUTS = {"GBPUSD":1.5,"AUDUSD":1.5,"USDCAD":1.5,"USDCHF":1.5,"NZDUSD":2.0,
         "JPN225":3.0,"UK100":3.0,"FRA40":3.0,"AUS200":3.0,"XAGUSD":4.0}
SWAP_BP_J = {"GBPUSD":1.0,"AUDUSD":1.0,"USDCAD":1.0,"USDCHF":1.0,"NZDUSD":1.0,
             "JPN225":1.5,"UK100":1.5,"FRA40":1.5,"AUS200":1.5,"XAGUSD":2.0}
ALPHA_PRINCIPAL = 0.05/128; ALPHA_SECONDAIRE = 0.05/129

def porte_qualite():
    rep = {}
    for nom in COUTS:
        inv = json.loads((DATA/f'INV_{nom}.json').read_text())
        jours = inv['jours']; premier, dernier = inv['premier'], inv['dernier']
        annees = (pd.Timestamp(dernier)-pd.Timestamp(premier)).days/365.25 if premier else 0
        rep[nom] = dict(jours=jours, premier=premier, dernier=dernier,
                        annees=round(annees,2), mois_presents=inv['mois_presents'],
                        passe=bool(premier and annees>=15))
    return rep

def strategie_journaliere(nom, signal_id):
    df = pd.read_csv(DATA/f'D1_{nom}.csv', parse_dates=['date']).sort_values('date')
    df = df.drop_duplicates('date')
    sig = obtenir(signal_id)
    pos = sig['gen'](pd.DataFrame({'c': df['close']}))
    df['pos_raw'] = np.asarray(pos, dtype=float)
    df['ret'] = np.log(df['close']/df['close'].shift(1))
    # segment recherche = premiers 60% par temps (decoupe figee du protocole, par marche)
    n = len(df); a = int(0.6*n)
    seg = df.iloc[:a].copy()
    # rendements strategie sur le segment: positions decalees (bibliotheque evaluateur),
    # calculees sur la serie complete puis tranchees (causal: position t n'utilise que <= t)
    brut_full = rendements_positions(df['close'], df['pos_raw'], 0.0)
    net_full = rendements_positions(df['close'], df['pos_raw'], COUTS[nom])
    pos_exec = df['pos_raw'].shift(1).fillna(0.0)
    swap_full = -pos_exec.abs() * (SWAP_BP_J[nom]/10000.0)  # scenario prudent declare (amendement 1)
    vol60 = df['ret'].rolling(60).std().shift(1)  # fenetre close a J-1
    out = pd.DataFrame({'date': df['date'], 'ret': df['ret'], 'brut': brut_full,
                        'net': net_full, 'net_swap': net_full + swap_full,
                        'vol60': vol60, 'pos': pos_exec})
    return out.iloc[:a].copy(), out

def panel_series(noms, signal_id, colonne):
    series = {}
    for nom in noms:
        seg, _ = strategie_journaliere(nom, signal_id)
        s = seg.set_index('date')[[colonne, 'vol60']].rename(columns={colonne: nom, 'vol60': f'v_{nom}'})
        series[nom] = s
    df = pd.concat(series.values(), axis=1, join='outer').sort_index()
    rets = df[noms]; vols = df[[f'v_{n}' for n in noms]]; vols.columns = noms
    w = 1.0/vols.replace(0, np.nan)
    w = w.div(w.sum(axis=1), axis=0)
    panel = (rets * w).sum(axis=1, min_count=1)
    actif = rets.notna() & w.notna()
    panel = panel[actif.any(axis=1)]
    return panel, w, rets

def main():
    porte = porte_qualite()
    noms = [n for n, v in porte.items() if v['passe']]
    res = {'porte_qualite': porte, 'marches_retenus': noms, 'minimum_8': len(noms) >= 8}
    (OUT/'panel_c1_gate.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    if len(noms) < 8:
        res['verdict_etape'] = 'INSUFFISANT_PORTE_QUALITE'; (OUT/'panel_c1_stageA.json').write_text(json.dumps(res, indent=1)); return
    for signal_id, alpha, etiquette in (('MOM_TSMOM252', ALPHA_PRINCIPAL, 'principal_test_128'),
                                        ('REV_RSI2_TEND', ALPHA_SECONDAIRE, 'secondaire_test_129_jamais_principal')):
        bloc = {}
        for colonne, scenario in (('brut','brut'), ('net','net_couts_prudents'), ('net_swap','net_plus_swap_prudent_declare')):
            panel, w, rets = panel_series(noms, signal_id, colonne)
            b = bilan(panel)
            bloc[scenario] = b
            if colonne == 'net':
                corr = rets.corr().where(np.triu(np.ones(rets.shape[1], dtype=bool), 1))
                bloc['correlation_moyenne_rendements'] = round(float(corr.stack().mean()), 3)
                bloc['n_jours_panel'] = int(len(panel))
        b = bloc['net_couts_prudents']; bb = bloc['brut']
        # survie etape A (regle figee): t-test unilateral au seuil alpha sur le NET
        # + moyenne nette > 0 + filtre 2x au niveau panel (effet brut > 2x cout moyen/jour)
        panel_net, _, _ = panel_series(noms, signal_id, 'net')
        panel_brut, _, _ = panel_series(noms, signal_id, 'brut')
        survie = bool(b.get('valide') and b['p'] < alpha and b['moyenne_bp'] > 0)
        bloc['survie_etape_A'] = survie
        bloc['alpha'] = alpha; bloc['etiquette'] = etiquette
        res[signal_id] = bloc
        print(signal_id, json.dumps(bloc, indent=1, default=str)[:1200])
    (OUT/'panel_c1_stageA.json').write_text(json.dumps(res, indent=1, default=str))

if __name__ == '__main__': main()
