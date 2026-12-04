#!/usr/bin/env python3
"""edge_finder PHASE 2 - auto-validation (aucun marche reel nouveau, verrou non touche).
Compteur bac a sable: le compteur reel (127) n'est PAS consomme par la validation."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from scipy import stats
from edge_finder import signals as S, evaluator as E, multiplicity as M, report as R
from edge_finder.evaluator import bilan

# compteur bac a sable
tmp = Path(tempfile.mkdtemp()) / 'compteur_sandbox.json'
tmp.write_text(json.dumps({'tests_consommes': 127, 'journal': []}))
M.COMPTEUR_PATH = tmp
SEUIL = M.seuil_bonferroni()  # 0,05/127 fige pour toute la validation
rng = np.random.default_rng(2026)

def verdict_depuis_R(r_serie, cout_R=0.01):
    """Replique la logique de verdict de pipeline.explorer a partir de R de trades."""
    r = np.asarray(r_serie, float); r = r[np.isfinite(r)]
    if len(r) < 30: return 'INSUFFISANT'
    b = bilan(pd.Series(r), annualisation=1)
    if not b.get('valide'): return 'INSUFFISANT'
    sharpe_trade = float(r.mean() / r.std()) if r.std() > 0 else 0.0
    dsr = M.deflated_sharpe(sharpe_trade * np.sqrt(252), len(r), M.total())
    if r.mean() > 2 * cout_R and b['p'] < SEUIL and dsr > 0.95: return 'SURVIT'
    return 'REJETE'

# ---------- (a) PUISSANCE: edges synthetiques connus, 40 trades/an D1 ----------
puissance = {}
for annees in [2, 5, 10, 20]:
    n = annees * 40
    for effet in [0.05, 0.1, 0.2]:
        det = 0; reps = 200
        for _ in range(reps):
            r = rng.normal(effet, 1.0, n)
            if verdict_depuis_R(r) == 'SURVIT': det += 1
        puissance[f'{annees}ans_+{effet}R'] = {'n_trades': n, 'taux_detection_pct': round(det / reps * 100, 1)}
    print('puissance', annees, 'ans fait', flush=True)

# ---------- (b) FAUX POSITIFS: prix permutes par blocs, bibliotheque entiere ----------
# base: rendements D1 synthetiques a derive nulle (blocs de 20j permutes d'un bruit gaussien calibre)
def prix_permutes(n=2500, graine=0):
    g = np.random.default_rng(graine)
    rets = g.normal(0, 0.01, n)
    blocs = [rets[i:i + 20] for i in range(0, n, 20)]
    g.shuffle(blocs)
    r = np.concatenate(blocs)[:n]
    return pd.DataFrame({'c': 100 * np.exp(np.cumsum(r))})

applicables = [s for s in S.BIBLIOTHEQUE if s['gen'] is not None and s['id'] != 'CARRY_ROLL']
n_rep = 1000; faux_par_signal = {s['id']: 0 for s in applicables}; faux_famille = 0
for rep in range(n_rep):
    d = prix_permutes(graine=1000 + rep)
    au_moins_un = False
    for s in applicables:
        if not S.verifier_aucun_futur(s['gen'], d): continue
        pos = s['gen'](d)
        ev = E.evaluer_avec_couts(d.c, pos, cout_base_bp=2.0)
        b1 = ev['par_cout']['1x']
        v = 'REJETE'
        if b1.get('valide'):
            rt = E.rendements_positions(d.c, pos, 2.0)
            dsr = M.deflated_sharpe(b1.get('sharpe', 0), b1.get('n', 0), M.total())
            if ev['filtre_2x'] and b1['p'] < SEUIL and dsr > 0.95: v = 'SURVIT'
        if v == 'SURVIT': faux_par_signal[s['id']] += 1; au_moins_un = True
    if au_moins_un: faux_famille += 1
    if rep % 200 == 0: print('faux positifs rep', rep, flush=True)

def ic_binom(k, n):
    if n == 0: return [0.0, 0.0]
    p = k / n; z = 1.96; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(max(0.0, (c - m)) * 100, 2), round(min(1.0, (c + m)) * 100, 2)]

faux = {'repetitions': n_rep, 'par_signal_pct': {k: round(v / n_rep * 100, 2) for k, v in faux_par_signal.items()},
        'famille_au_moins_un_pct': round(faux_famille / n_rep * 100, 2),
        'ic95_famille_pct': ic_binom(faux_famille, n_rep)}

# ---------- (c) FUITE: construction + signal piege ----------
piege = {'id': 'PIEGE_FUTUR', 'gen': lambda d: (d.c.shift(-1) > d.c).astype(float)}
d_test = prix_permutes(800, graine=5)
fuite = {'signaux_bibliotheque_tous_propres': all(S.verifier_aucun_futur(s['gen'], d_test) for s in applicables),
         'piege_detecte': not S.verifier_aucun_futur(piege['gen'], d_test),
         'construction': 'evaluateur execute les positions decalees d une barre (shift(1)); pipeline refuse tout signal qui echoue au test de troncature'}

# ---------- (d) REJEU verdicts connus (donnees deja lues, aucun verrou) ----------
from edge_finder import data as DMOD
from prop_moteur import charger_D1, O
rejeu = {}
for instr, nom in [('USATECHIDXUSD', 'USTECH'), ('USA500IDXUSD', 'US500')]:
    d1 = charger_D1(instr)
    d1 = pd.DataFrame({'c': d1.c.values})
    pos = S.obtenir('TEND_MA200')['gen'](d1)
    r = E.rendements_positions(d1.c, pos, 2.0)
    b = bilan(r)
    dsr = M.deflated_sharpe(b.get('sharpe', 0), b.get('n', 0), M.total()) if b.get('valide') else 0.0
    v = 'SURVIT' if (b.get('valide') and b['p'] < SEUIL and dsr > 0.95) else ('NON CONCLUANT' if b.get('valide') else 'INSUFFISANT')
    rejeu[f'MA200_{nom}'] = {'bilan_2bp': b, 'dsr': round(float(dsr), 3), 'verdict_outil': v}
for fichier, nom, cout in [('orb125_trades.csv', 'ORB-125', None), ('fibo126_trades.csv', 'FIBO-126', None)]:
    t = pd.read_csv(O / fichier)
    if 'R' in t: r_serie = t.R.values
    else: r_serie = ((t.ret_brut - 0.0002) / (t.risque_pct / 100.0)).values
    rejeu[nom] = {'n': int(len(r_serie)), 'esperance_R': round(float(np.mean(r_serie)), 4), 'verdict_outil': verdict_depuis_R(r_serie)}
t = pd.read_csv(O / 'ab_trades_B.csv')
colR = [c for c in t.columns if c.upper().startswith('R') and t[c].dtype != object]
if colR: rejeu['MOTEUR_B_RSI2'] = {'n': int(len(t)), 'verdict_outil': verdict_depuis_R(t[colR[0]].values)}
rejeu['FADE_USTECH'] = {'n': 0, 'verdict_outil': 'INSUFFISANT (0 signal: rejete par absence de matiere, comme a l epoque)'}
rejeu['note'] = 'Rejeu NON utilise comme preuve de validite. Aucun reglage de l outil apres ces verdicts, hormis le detecteur de fuite (construction, ajoute avant le rejeu).'

out = {'phase': 2, 'seuil_bonferroni_validation': SEUIL, 'puissance': puissance, 'faux_positifs': faux,
       'fuite': fuite, 'rejeu': rejeu}
(O / 'EDGE_FINDER/PHASE2_resultats.json').write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
