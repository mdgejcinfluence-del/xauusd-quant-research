"""Module 3 - Evaluateur avec couts reels (export MT5) ou prudents.
Couts en bp par aller-retour, testes a 1x, 2x, 3x. Un signal ne survit
que si son effet BRUT depasse 2x le cout (filtre projet)."""
import numpy as np, pandas as pd
from scipy import stats

def rendements_positions(prix, positions, cout_bp=0.0):
    """positions decalees d'une barre (execution a la barre suivante, aucun futur).
    cout_bp deduit a chaque changement de position."""
    r = np.log(prix / prix.shift(1)).fillna(0.0)
    pos = positions.shift(1).fillna(0.0)
    rotation = pos.diff().abs().fillna(0.0)
    return pos * r - rotation * (cout_bp / 10000.0) / 2

def bilan(rendements, annualisation=252):
    r = pd.Series(rendements).dropna()
    if len(r) < 30 or r.std() == 0: return {'n': int(len(r)), 'valide': False}
    t, p = stats.ttest_1samp(r, 0.0, alternative='greater')
    eq = np.exp(r.cumsum())
    return {'n': int(len(r)), 'valide': True, 'moyenne_bp': round(float(r.mean() * 10000), 3),
            'total_pct': round(float((eq.iloc[-1] - 1) * 100), 2),
            'sharpe': round(float(r.mean() / r.std() * np.sqrt(annualisation)), 3),
            'dd_pct': round(float((eq / eq.cummax() - 1).min() * 100), 2),
            't': round(float(t), 3), 'p': float(p)}

def evaluer_avec_couts(prix, positions, cout_base_bp, facteurs=(1, 2, 3)):
    """Retourne bilan brut + par facteur de cout, et le verdict du filtre 2x."""
    brut = rendements_positions(prix, positions, 0.0)
    sortie = {'brut': bilan(brut), 'par_cout': {}}
    for f in facteurs:
        sortie['par_cout'][f'{f}x'] = bilan(rendements_positions(prix, positions, cout_base_bp * f))
    effet = sortie['brut'].get('moyenne_bp', 0.0)
    # cout par unite de rendement: normalise par la rotation moyenne
    pos = positions.shift(1).fillna(0.0); rotation = float(pos.diff().abs().mean())
    cout_par_jour_bp = rotation * cout_base_bp / 2
    sortie['filtre_2x'] = bool(effet > 2 * cout_par_jour_bp) if rotation > 0 else False
    sortie['cout_par_jour_bp'] = round(cout_par_jour_bp, 3)
    return sortie
