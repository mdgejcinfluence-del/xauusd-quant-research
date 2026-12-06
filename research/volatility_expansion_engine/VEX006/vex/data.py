"""Modules 1 (Data Input) et 2 (Data Quality). Aucune donnee fabriquee:
une barre manquante est un trou declare, jamais interpolee."""
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Bar:
    ts: datetime
    bid_c: float
    ask_c: float
    bid_o: float = None; bid_h: float = None; bid_l: float = None
    ask_o: float = None; ask_h: float = None; ask_l: float = None
    @property
    def mid(self): return (self.bid_c + self.ask_c) / 2.0
    @property
    def spread_bp(self):
        return (self.ask_c - self.bid_c) / self.bid_c * 1e4 if self.bid_c > 0 else None

OK, GAP, STALE, BAD_SPREAD, MISSING = "OK","GAP","STALE","BAD_SPREAD","MISSING"

def data_input(rows):
    """rows: dicts avec ts (datetime), bid_c, ask_c. Retourne (barres, diagnostics).
    Doublons dedupliques et comptes; desordre rejete et compte."""
    bars, seen, diag = [], set(), {"duplicates": 0, "out_of_order": 0}
    last = None
    for r in rows:
        ts = r["ts"]
        if ts in seen: diag["duplicates"] += 1; continue
        if last is not None and ts < last: diag["out_of_order"] += 1; continue
        seen.add(ts); last = ts
        bars.append(Bar(ts=ts, bid_c=float(r["bid_c"]), ask_c=float(r["ask_c"]),
                        bid_o=r.get("bid_o"), bid_h=r.get("bid_h"), bid_l=r.get("bid_l"),
                        ask_o=r.get("ask_o"), ask_h=r.get("ask_h"), ask_l=r.get("ask_l")))
    return bars, diag

def quality_flags(bars, max_gap_seconds, stale_run=3):
    """STALE seulement si le prix median est fige depuis stale_run barres
    (une seule cloture inchangee n'est pas un flux gele)."""
    flags = []
    run = 1
    for i, b in enumerate(bars):
        f = OK
        if i > 0 and b.mid == bars[i-1].mid: run += 1
        else: run = 1
        if b.bid_c <= 0 or b.ask_c <= 0 or b.ask_c < b.bid_c: f = BAD_SPREAD
        elif i > 0:
            gap = (b.ts - bars[i-1].ts).total_seconds()
            if gap > max_gap_seconds: f = GAP
            elif run >= stale_run: f = STALE
        flags.append(f)
    return flags
