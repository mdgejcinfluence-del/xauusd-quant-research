"""Qualification economique. Regles: prix executables Bid/Ask; couts inconnus => NOT_COMPUTABLE.
On ne fabrique jamais un spread, un swap ou un slippage."""
import json, pathlib
PROFILES=json.loads(pathlib.Path(__file__).resolve().parent.parent.joinpath("config/cost_profiles.json").read_text())
def net_long(entry_ask, exit_bid, extra_bp=0.0):
    return round((exit_bid-entry_ask)/entry_ask*1e4-extra_bp,3)
def net_short(entry_bid, exit_ask, extra_bp=0.0):
    return round((entry_bid-exit_ask)/entry_bid*1e4-extra_bp,3)
def qualify(has_bid_ask, profile_name, nights=0):
    p=PROFILES[profile_name]
    if not has_bid_ask: return {"status":"NOT_COMPUTABLE","reason":"pas de Bid/Ask: simulation incomplete"}
    missing=[k for k in ("commission_per_lot","slippage_bp") if p.get(k) is None]
    swap_ok = p.get("swap_long_points") is not None if nights>0 else True
    if missing or not swap_ok: return {"status":"NOT_COMPUTABLE","reason":f"couts inconnus: {missing}, swap_ok={swap_ok}"}
    return {"status":"COMPUTABLE","profile":profile_name}
def breakeven_slippage_bp(gross_bp, known_costs_bp):
    """Sensibilite: slippage qui annule l avantage brut (scenario etiquete, pas un cout reel)."""
    return round(gross_bp-known_costs_bp,3)
