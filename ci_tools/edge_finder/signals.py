"""Module 2 - Bibliotheque de signaux FERMEE, ecrite d'avance.
Chaque famille: raison economique + parametres standards publies.
INTERDIT d'ajouter un signal apres avoir vu des resultats (toute
addition exige un amendement au registre AVANT usage, compteur +1/famille).
Un signal retourne une serie de positions ciblees (-1, 0, +1) indexee
comme les barres, SANS aucun regard futur (decalage verifie en Phase 2c)."""

def _rsi(c, n=2):
    d = c.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0)
    ru = up.ewm(alpha=1 / n, adjust=False).mean(); rd = dn.ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + ru / rd.replace(0, 1e-12))

BIBLIOTHEQUE = [
 {'id': 'TEND_MA200', 'famille': 'tendance',
  'raison': "Prime de risque + inertie des flux: rester long au-dessus de la moyenne 200j capte la derive et evite les marches baissiers prolonges (Faber 2007).",
  'params': {'ma': 200}, 'gen': lambda d: (d.c > d.c.rolling(200).mean()).astype(float)},
 {'id': 'MOM_TSMOM252', 'famille': 'momentum',
  'raison': "Momentum temporel: sous-reaction a l'information, flux lents (Moskowitz, Ooi, Pedersen 2012). Signe du rendement 252j.",
  'params': {'lookback': 252}, 'gen': lambda d: (d.c.pct_change(252) > 0).astype(float) * 2 - 1},
 {'id': 'REV_RSI2_TEND', 'famille': 'reversion',
  'raison': "Sur-reaction courte dans une tendance: le vendeur impatient paie le fournisseur de liquidite (Connors RSI2, filtre MA200).",
  'params': {'rsi': 2, 'seuil': 10, 'ma': 200},
  'gen': lambda d: (((_rsi(d.c, 2) < 10) & (d.c > d.c.rolling(200).mean()))).astype(float)},
 {'id': 'REV_Z20', 'famille': 'reversion',
  'raison': "Retour a la moyenne a 20j: desequilibres temporaires d'inventaire des teneurs de marche.",
  'params': {'fenetre': 20, 'z': 2.0},
  'gen': lambda d: ((d.c - d.c.rolling(20).mean()) / d.c.rolling(20).std() < -2.0).astype(float)},
 {'id': 'SAIS_NUIT', 'famille': 'saisonnalite',
  'raison': "Asymetrie nuit/seance: information et couverture hors seance cash, prise de profit en seance (litterature overnight/intraday). Long chaque nuit, plat le jour. Necessite barres intraday avec cloture/ouverture de seance.",
  'params': {}, 'gen': None},  # generateur specialise (positions par construction nuit), voir evaluateur intraday
 {'id': 'VOL_BREAKOUT20', 'famille': 'volatilite',
  'raison': "Contraction->expansion: apres compression de volatilite, les flux directionnels paient la cassure (Bollinger squeeze, Turtle Donchian 20j).",
  'params': {'canal': 20},
  'gen': lambda d: (d.c > d.c.rolling(20).max().shift(1)).astype(float)},
 {'id': 'CARRY_ROLL', 'famille': 'carry',
  'raison': "Prime de portage/roll yield: etre long les marches a carry positif capte la compensation du risque de stockage/financement. ACTIF seulement si les donnees de carry existent (colonne carry).",
  'params': {}, 'gen': lambda d: (d['carry'] > 0).astype(float) * 2 - 1 if 'carry' in d else None},
]
IDS = [s['id'] for s in BIBLIOTHEQUE]
def obtenir(signal_id):
    for s in BIBLIOTHEQUE:
        if s['id'] == signal_id: return s
    raise KeyError(f'signal hors bibliotheque fermee: {signal_id}')

def verifier_aucun_futur(gen, df, points=(0.5, 0.7, 0.9)):
    """Test de fuite par troncature: les positions calculees sur les donnees
    tronquees a k doivent etre identiques a celles des donnees completes
    sur la partie commune. Un signal qui regarde le futur echoue ici."""
    import pandas as pd
    complet = gen(df)
    if complet is None: return True
    for frac in points:
        k = int(len(df) * frac)
        partiel = gen(df.iloc[:k])
        if partiel is None: continue
        a = pd.Series(complet).iloc[:k].fillna(0).values
        b = pd.Series(partiel).fillna(0).values
        if len(a) != len(b) or not (a == b).all(): return False
    return True
