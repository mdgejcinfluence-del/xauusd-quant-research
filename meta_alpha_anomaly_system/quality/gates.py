"""Portes de qualite explicites. Aucune donnee n est supprimee silencieusement: on classe."""
def classify_window(frozen_pct, day_present=True, crosses_absent_day=False):
    if not day_present or crosses_absent_day: return "UNUSABLE_MISSING_DAY"
    if frozen_pct>30: return "EXCLUDED_FROZEN_GT30"
    if frozen_pct>10: return "DEGRADED_FROZEN_10_30"
    return "CLEAN"
def corpus_verdict(missing_weekdays, months_total, frozen_pct, has_bid_ask, provenance_known):
    if not provenance_known: base="PROVENANCE_UNKNOWN"
    elif missing_weekdays==0 and frozen_pct<10 and has_bid_ask: base="ACCEPTED"
    elif has_bid_ask: base="ACCEPTED_WITH_LIMITATIONS"
    else: base="PARTIALLY_USABLE"
    return base
