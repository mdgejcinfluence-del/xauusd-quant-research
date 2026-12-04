"""Module 4 - Controle des faux positifs: compteur global, Bonferroni,
Benjamini-Hochberg (FDR), Deflated Sharpe (Bailey & Lopez de Prado),
test de realite de White (bootstrap stationnaire sur le max), hasard
conditionne par flips de signes."""
import json
from pathlib import Path
import numpy as np
from scipy import stats

COMPTEUR_PATH = Path(__file__).with_name('compteur_tests.json')

def _lire():
    if COMPTEUR_PATH.exists(): return json.loads(COMPTEUR_PATH.read_text())
    from . import PROJECT_TESTS_ALREADY_CONSUMED as base
    return {'tests_consommes': base, 'journal': []}

def consommer(test_id, detail=''):
    """A appeler AVANT toute evaluation d'un signal. Irreversible."""
    c = _lire(); c['tests_consommes'] += 1
    c['journal'].append({'numero': c['tests_consommes'], 'test': test_id, 'detail': detail})
    COMPTEUR_PATH.write_text(json.dumps(c, indent=1))
    return c['tests_consommes']

def total(): return _lire()['tests_consommes']
def seuil_bonferroni(alpha=0.05): return alpha / total()

def benjamini_hochberg(pvals, q=0.05):
    p = np.asarray(pvals, float); n = len(p); ordre = np.argsort(p)
    seuils = q * (np.arange(1, n + 1)) / n
    passe = p[ordre] <= seuils
    garde = np.zeros(n, bool)
    if passe.any():
        k = int(np.max(np.where(passe)[0])); garde[ordre[:k + 1]] = True
    return garde

def deflated_sharpe(sharpe_obs, n_trades, n_essais, skew=0.0, kurt=3.0, t_annees=1.0):
    """Probabilite que le vrai Sharpe > 0 en tenant compte du nombre d'essais."""
    if n_trades < 10: return 0.0
    sr = sharpe_obs / np.sqrt(252)  # par jour approx si annualise 252
    var_sr = (1 - skew * sr + ((kurt - 1) / 4) * sr ** 2) / (n_trades - 1)
    e_max = (1 - 0.5772156649) * stats.norm.ppf(1 - 1 / max(n_essais, 2)) + 0.5772156649 * stats.norm.ppf(1 - 1 / (max(n_essais, 2) * np.e))
    sr0 = e_max * np.sqrt(max(var_sr, 1e-12))
    return float(stats.norm.cdf((sr - sr0) / np.sqrt(max(var_sr, 1e-12))))

def white_reality_check(matrice_rendements, n_boot=500, graine=7):
    """matrice: colonnes = signaux (rendements journaliers alignes).
    Teste H0: le meilleur signal n'a pas d'esperance > 0. Bootstrap par blocs."""
    rng = np.random.default_rng(graine)
    X = np.nan_to_num(np.asarray(matrice_rendements, float))
    n, k = X.shape
    if n < 30 or k == 0: return {'p_white': 1.0, 'valide': False}
    moyennes = X.mean(0); stat_obs = float(moyennes.max())
    centre = X - moyennes
    compte = 0
    for _ in range(n_boot):
        idx = np.concatenate([np.arange(s, min(s + 20, n)) for s in rng.integers(0, n, size=n // 20 + 1)])[:n]
        if float(centre[idx].mean(0).max()) >= stat_obs: compte += 1
    return {'p_white': (compte + 1) / (n_boot + 1), 'valide': True, 'meilleure_moyenne_bp': round(stat_obs * 10000, 3)}

def hasard_conditionne(rendements_trades, n_boot=1000, graine=11):
    """Flips de signes sur les R de trades: distribution de la moyenne sous H0."""
    rng = np.random.default_rng(graine)
    r = np.asarray(rendements_trades, float); r = r[np.isfinite(r)]
    if len(r) < 10: return {'valide': False}
    obs = float(r.mean())
    flips = (rng.choice([-1, 1], size=(n_boot, len(r))) * r).mean(1)
    return {'valide': True, 'moyenne_observee': round(obs, 4),
            'percentile': round(float((flips < obs).mean() * 100), 1),
            'p': float((flips >= obs).mean())}
