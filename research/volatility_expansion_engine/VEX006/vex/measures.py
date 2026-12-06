"""Modules 3 a 6: mesures mathematiques (spec VEX-005 section 1-4).
Fonctions pures sur des listes; NaN explicite si fenetre incomplete."""
import math
from statistics import median

def log_returns(mids):
    return [None] + [math.log(mids[i]/mids[i-1]) if mids[i] > 0 and mids[i-1] > 0 else None
                     for i in range(1, len(mids))]

def realized_vol(rets, t, w):
    """RV en bp sur les w derniers rendements se terminant en t (inclus)."""
    seg = rets[t-w+1:t+1]
    if len(seg) < w or any(x is None for x in seg): return None
    return math.sqrt(sum(x*x for x in seg)) * 1e4

def bipower_vol(rets, t, w):
    seg = rets[t-w:t+1]  # w produits demandent w+1 rendements
    if len(seg) < w+1 or any(x is None for x in seg): return None
    s = sum(abs(seg[i]) * abs(seg[i-1]) for i in range(1, len(seg)))
    return math.sqrt((math.pi/2) * (w/(w-1)) * s) * 1e4

def jump_share(rv, bv):
    if rv is None or bv is None or rv <= 0: return None
    return max(0.0, (rv*rv - bv*bv) / (rv*rv))

def jump_class(js, cfg):
    if js is None: return "UNKNOWN_JUMP"
    return "JUMP_DOMINANT" if js > cfg.jump_share_max else "GRADUAL"

def parkinson_vol(bars, t, w):
    """Estimateur de controle depuis les extremes mid (si disponibles)."""
    seg = bars[t-w+1:t+1]
    if len(seg) < w: return None
    vals = []
    for b in seg:
        h = (b.bid_h + b.ask_h)/2 if b.bid_h is not None and b.ask_h is not None else None
        l = (b.bid_l + b.ask_l)/2 if b.bid_l is not None and b.ask_l is not None else None
        if h is None or l is None or l <= 0: return None
        vals.append(math.log(h/l) ** 2)
    return math.sqrt(sum(vals) / (4 * math.log(2))) * 1e4  # variance fenetre: somme des variances par barre

def seasonal_profile(history, slot, current_date, cfg):
    """history: liste de (date, slot, rv) PASSES uniquement. Mediane du meme
    creneau sur cfg.profile_days jours precedents, jour courant exclu."""
    vals = [rv for (d, s, rv) in history
            if s == slot and d < current_date and (current_date - d).days <= cfg.profile_days
            and rv is not None]
    if len(vals) < cfg.profile_min_obs: return None, len(vals)
    return median(vals), len(vals)

def percentile_rank(value, past_values):
    if value is None or not past_values: return None
    return sum(1 for v in past_values if v <= value) / len(past_values)
