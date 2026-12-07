"""Familles de decouverte. Chaque scanner retourne des candidats EXPLORATOIRES avec effet, n, dispersion.
Aucun scanner ne qualifie: la validation (statistics) et les couts (economic_qualification) decident ensuite."""
import statistics as st
def _bp(a,b): return (b-a)/a*1e4
def session_drift(bars_h1):
    """Anomalies temporelles: rendement moyen par fenetre horaire UTC (prix uniques ou mid)."""
    by={}
    for i in range(1,len(bars_h1)):
        h=bars_h1[i]["ts"].hour
        by.setdefault(h,[]).append(_bp(bars_h1[i-1]["close"],bars_h1[i]["close"]))
    return [{"family":"TEMPORAL_SESSION","condition":f"hour_utc={h}","n":len(v),
             "effect_bp":round(st.mean(v),3),"median_bp":round(st.median(v),3),
             "sd_bp":round(st.pstdev(v),2) if len(v)>1 else None} for h,v in sorted(by.items())]
def volatility_regimes(bars, window=20):
    """Anomalies de volatilite: rendement moyen conditionnel au regime de volatilite passee (terciles)."""
    rets=[_bp(bars[i-1]["close"],bars[i]["close"]) for i in range(1,len(bars))]
    vols=[]
    for i in range(len(rets)):
        seg=rets[max(0,i-window):i]; vols.append(st.pstdev(seg) if len(seg)>5 else None)
    pairs=[(v,r) for v,r in zip(vols,rets) if v is not None]
    if len(pairs)<90: return []
    vs=sorted(p[0] for p in pairs); t1,t2=vs[len(vs)//3],vs[2*len(vs)//3]
    out=[]
    for name,cond in [("low_vol",lambda v:v<=t1),("mid_vol",lambda v:t1<v<=t2),("high_vol",lambda v:v>t2)]:
        rs=[r for v,r in pairs if cond(v)]
        if rs: out.append({"family":"VOLATILITY_REGIME","condition":name,"n":len(rs),"effect_bp":round(st.mean(rs),3),"median_bp":round(st.median(rs),3),"sd_bp":round(st.pstdev(rs),2)})
    return out
def dislocation_reversion(bars, window=20, z=2.0):
    """Anomalies de prix: rendement suivant apres dislocation |ret| > z*sd passee."""
    rets=[_bp(bars[i-1]["close"],bars[i]["close"]) for i in range(1,len(bars))]
    after=[]
    for i in range(window,len(rets)-1):
        seg=rets[i-window:i]; sd=st.pstdev(seg)
        if sd>0 and abs(rets[i])>z*sd: after.append(-rets[i+1] if rets[i]>0 else abs(rets[i+1])* (1 if rets[i+1]<0 else -1)*-1)
    # definition propre: rendement suivant aligne CONTRE la dislocation (fade)
    after=[]
    for i in range(window,len(rets)-1):
        seg=rets[i-window:i]; sd=st.pstdev(seg)
        if sd>0 and abs(rets[i])>z*sd: after.append(-rets[i+1]* (1 if rets[i]>0 else -1))
    if not after: return []
    return [{"family":"PRICE_DISLOCATION_FADE","condition":f"|ret|> {z}sd passee, fade 1 barre","n":len(after),"effect_bp":round(st.mean(after),3),"median_bp":round(st.median(after),3),"sd_bp":round(st.pstdev(after),2)}]
