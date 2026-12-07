"""Porte 1 - integrite des donnees. Entrees: barres dict(ts, open, high, low, close, bid_c?, ask_c?)."""
from datetime import datetime

def audit_bars(bars, expected_seconds=None):
    n=len(bars); issues={"duplicates":0,"out_of_order":0,"invalid_prices":0,"negative_spread":0,"zero_spread":0,"frozen":0,"gaps":[]}
    seen=set(); prev=None
    for b in bars:
        ts=b["ts"]
        if ts in seen: issues["duplicates"]+=1
        seen.add(ts)
        if prev is not None and ts<prev: issues["out_of_order"]+=1
        if min(b["open"],b["high"],b["low"],b["close"])<=0: issues["invalid_prices"]+=1
        if b["open"]==b["high"]==b["low"]==b["close"]: issues["frozen"]+=1
        if b.get("ask_c") is not None and b.get("bid_c") is not None:
            if b["ask_c"]<b["bid_c"]: issues["negative_spread"]+=1
            if b["ask_c"]==b["bid_c"]: issues["zero_spread"]+=1
        if prev is not None and expected_seconds:
            gap=(ts-prev).total_seconds()
            if gap>expected_seconds*1.5: issues["gaps"].append((prev.isoformat(),ts.isoformat(),int(gap)))
        prev=ts
    return {"n_bars":n,"frozen_pct":round(100*issues["frozen"]/n,3) if n else 0.0,
            "first":bars[0]["ts"].isoformat() if n else None,"last":bars[-1]["ts"].isoformat() if n else None,**issues}
