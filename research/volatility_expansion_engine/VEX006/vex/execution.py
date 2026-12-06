"""Module 11: conditions d'exécution, séparées de la détection.
Le slippage FTMO n'a jamais été mesuré: il est DÉCLARÉ, pas modélisé."""
def execution_status(bar, state, flag, past_spreads, cfg, event_age_ok=True):
    causes = ["SLIPPAGE_NOT_MODELLED"]
    if bar.spread_bp is None: return "EXEC_BLOCKED", causes + ["SPREAD_MISSING"]
    if flag != "OK": causes.append("DATA_QUALITY")
    q = None
    if past_spreads:
        q = sum(1 for s in past_spreads if s <= bar.spread_bp) / len(past_spreads)
        if q >= cfg.spread_quantile_block: return "EXEC_BLOCKED", causes + ["SPREAD_EXTREME_QUANTILE"]
    if cfg.degraded_slots_enabled and cfg.degraded_slot_start_hour <= bar.ts.hour < cfg.degraded_slot_end_hour:
        causes.append("DEGRADED_SLOT_CONFIGURED")
    if not event_age_ok: causes.append("EVENT_STALE")
    status = "EXEC_DEGRADED" if len(causes) > 1 else "EXEC_OK"
    return status, causes
