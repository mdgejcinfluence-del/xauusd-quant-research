"""Audit spécifique Bid/Ask (ticks ou barres): aucun écart silencieux."""
def audit_bidask(rows):
    n=len(rows); inv=0; neg=0; extreme=0; spreads=[]
    for r in rows:
        b,a=r["bid"],r["ask"]
        if b<=0 or a<=0: inv+=1; continue
        if a<b: neg+=1
        sp=(a-b)/((a+b)/2)*1e4; spreads.append(sp)
        if sp>200: extreme+=1
    spreads.sort()
    med=spreads[len(spreads)//2] if spreads else None
    return {"n":n,"invalid_prices":inv,"negative_spread":neg,
            "extreme_spread_gt200bp":extreme,
            "spread_median_bp":round(med,3) if med is not None else None,
            "spread_p99_bp":round(spreads[int(.99*len(spreads))],3) if spreads else None}
def ticks_to_m1_bars(ticks):
    """Agrège des ticks en barres M1 Bid/Ask séparées (construction marquée DERIVED par l'appelant)."""
    out={}
    for t in ticks:
        minute=t["ts_ms"]//60000
        b=out.get(minute)
        if b is None:
            out[minute]={"ts_ms":minute*60000,"bid_o":t["bid"],"bid_h":t["bid"],"bid_l":t["bid"],"bid_c":t["bid"],
                         "ask_o":t["ask"],"ask_h":t["ask"],"ask_l":t["ask"],"ask_c":t["ask"],"tick_count":1}
        else:
            b["bid_h"]=max(b["bid_h"],t["bid"]); b["bid_l"]=min(b["bid_l"],t["bid"]); b["bid_c"]=t["bid"]
            b["ask_h"]=max(b["ask_h"],t["ask"]); b["ask_l"]=min(b["ask_l"],t["ask"]); b["ask_c"]=t["ask"]
            b["tick_count"]+=1
    return [out[k] for k in sorted(out)]
