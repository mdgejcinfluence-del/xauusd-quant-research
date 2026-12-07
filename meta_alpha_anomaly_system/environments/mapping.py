"""Cartographie des environnements (Master Directive, Etape 3).
Regles codees: variables declarees AVANT mesure (toute etiquette non declaree est rejetee);
labels causals (fenetre passee uniquement); n insuffisant => INSUFFICIENT_DATA, jamais interpole."""
import statistics as st
def causal_volatility_labels(returns, window=20, min_n=30):
    """Etiquette chaque observation par tercile de volatilite PASSEE (quantiles sur le passe seul, expansif)."""
    labels=[]; past_vols=[]
    for i,r in enumerate(returns):
        if i<window: labels.append(None); continue
        vol=st.pstdev(returns[i-window:i]); past_vols.append(vol)
        s=sorted(past_vols); t1=s[len(s)//3]; t2=s[2*len(s)//3] if len(s)>2 else s[-1]
        labels.append("low_vol" if vol<=t1 else ("high_vol" if vol>t2 else "mid_vol"))
    return labels
def causal_trend_labels(closes, window=20):
    labels=[]
    for i,c in enumerate(closes):
        if i<window: labels.append(None); continue
        labels.append("uptrend" if closes[i-1]>closes[i-window] else ("downtrend" if closes[i-1]<closes[i-window] else "flat"))
    return labels
def map_environments(observations, declared_variables, min_n=30):
    """observations: dicts {env: {variable: label}, return_bp: x}. Retourne la cartographie par variable/label."""
    for o in observations:
        for var in o.get("env",{}):
            if var not in declared_variables:
                raise ValueError(f"variable d'environnement non declaree avant mesure: {var} (anti-peche interdit)")
    out={}
    for var in declared_variables:
        groups={}
        for o in observations:
            lab=o.get("env",{}).get(var)
            if lab is not None: groups.setdefault(lab,[]).append(o["return_bp"])
        out[var]={}
        for lab,vals in sorted(groups.items()):
            n=len(vals)
            status="INSUFFICIENT_DATA" if n<min_n else ("FAVORABLE_CANDIDATE" if st.mean(vals)>0 else "UNFAVORABLE_OBSERVED")
            out[var][lab]={"n":n,"mean_bp":round(st.mean(vals),3) if vals else None,
                           "median_bp":round(st.median(vals),3) if vals else None,
                           "sd_bp":round(st.pstdev(vals),2) if n>1 else None,
                           "pct_positive":round(100*sum(1 for v in vals if v>0)/n,1) if n else None,
                           "status":status}
    return out
