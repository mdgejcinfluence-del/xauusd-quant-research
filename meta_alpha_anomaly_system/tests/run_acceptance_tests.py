"""Tests d acceptation REELS (executes, pas seulement ecrits). Usage: ADS_VENV=/tmp/ads-venv/bin/python meta_alpha_anomaly_system/tests/run_acceptance_tests.py"""
import sys, math, random, statistics as st
from datetime import datetime, timedelta
sys.path.insert(0, ".")
from meta_alpha_anomaly_system.data_audit.audit import audit_bars
from meta_alpha_anomaly_system.normalization.resample import resample
from meta_alpha_anomaly_system.discovery.scanners import session_drift, volatility_regimes, dislocation_reversion
from meta_alpha_anomaly_system.statistics.validation import block_bootstrap_ci, benjamini_hochberg, chronological_split, approx_pvalue
from meta_alpha_anomaly_system.economic_qualification.costs import net_long, net_short, qualify, breakeven_slippage_bp
from meta_alpha_anomaly_system.independence.dependence import pearson, co_loss_rate, classify_dependence
from meta_alpha_anomaly_system.quality.gates import classify_window

passed=[]; failed=[]
def check(name, cond):
    (passed if cond else failed).append(name); print(("PASS " if cond else "FAIL ")+name)

def gen(n=6000, seed=42, drift_hours=None, vol_spike=False):
    rng=random.Random(seed); price=2000.0; t0=datetime(2024,1,1); bars=[]
    for i in range(n):
        ts=t0+timedelta(hours=1)*i; r=rng.gauss(0,3)
        if drift_hours and ts.hour in drift_hours: r+=1.2
        if vol_spike and i> n//2: r=rng.gauss(0,9)
        o=price; price=max(1.0,price*(1+r/1e4)); c=price
        bars.append({"ts":ts,"open":o,"high":max(o,c),"low":min(o,c),"close":c,"volume":1.0})
    return bars

# Donnees
b=gen(100); b.append(dict(b[-1])); a=audit_bars(b)
check("doublon detecte", a["duplicates"]==1)
p=[dict(x) for x in gen(100)]; p[-1].update(open=-100,high=-100,low=-100,close=-100)
check("prix negatif detecte", audit_bars(p)["invalid_prices"]>=1)
r=resample(gen(180),60); 
m1=[{"ts":datetime(2024,1,1,0,m),"open":100+m,"high":101+m,"low":99+m,"close":100.5+m,"volume":1.0} for m in range(60)]
h1=resample(m1,60)
check("agregation OHLC M1->H1", len(h1)==1 and h1[0]["open"]==100 and h1[0]["close"]==159.5 and h1[0]["n"]==60)
check("porte gel>30% exclue", classify_window(45)=="EXCLUDED_FROZEN_GT30")

# Decouverte / statistiques
injected=gen(drift_hours={14}); sd=session_drift(injected)
top=max(sd,key=lambda c:abs(c["effect_bp"]))
null=gen(seed=7); nd=session_drift(null)
check("anomalie implantee retrouvee (heure 14)", top["condition"]=="hour_utc=14" and top["effect_bp"]>0.8)
check("serie nulle: pas d effet fort", max(abs(c["effect_bp"]) for c in nd)<0.6)
rows=list(range(100)); tr,va,ho=chronological_split(rows)
check("decoupage chronologique + holdout intact", tr[-1]<va[0]<ho[0] and len(ho)==20)
check("BH controle les faux positifs (p uniformes)", sum(benjamini_hochberg([.5]*20))==0)
check("BH detecte les vrais signaux", sum(benjamini_hochberg([0.0001]*5+[.5]*15))>=5)
ci=block_bootstrap_ci([1.0]*5+[2.0]*95,draws=500)
check("IC bootstrap borne", ci[0] is not None and ci[1]>=ci[0])
check("p-value petit effet nul", approx_pvalue(0.01,10,1000)>0.9)

# Economie: Bid/Ask par sens
check("long paie le spread (ask->bid)", net_long(100.30,100.10)==round((100.10-100.30)/100.30*1e4,3) and net_long(100.30,100.10)<0)
check("short paie le spread (bid->ask)", net_short(100.0,100.4)<0)
check("sans Bid/Ask => NOT_COMPUTABLE", qualify(False,"HFM")["status"]=="NOT_COMPUTABLE")
check("couts inconnus FTMO => NOT_COMPUTABLE", qualify(True,"FTMO_TARGET")["status"]=="NOT_COMPUTABLE")
check("swap manquant sur nuit => NOT_COMPUTABLE", qualify(True,"HISTORICAL_PROVIDER",nights=1)["status"]=="NOT_COMPUTABLE")
check("seuil d annulation", breakeven_slippage_bp(5.0,1.5)==3.5)

# Dependance
x=[1,-2,3,-1,2,-3,1.5,-0.5]; y=[2,-1,2.5,-2,1,-2.5,1,-1]
check("correlation elevee detectee", pearson(x,y)>0.8)
check("co-pertes comptées", co_loss_rate(x,y)>=0.3)
check("meme mecanisme jamais independant", classify_dependence(True,0.0,0.0)=="SAME_MECHANISM_NOT_INDEPENDENT")
check("dependance queue classee", classify_dependence(False,0.1,0.5)=="TAIL_DEPENDENT")

# Artefact de données simulé: barre gelée massive -> porte qualité doit bloquer
frozen=[{"ts":datetime(2024,1,1)+timedelta(minutes=i),"open":2000,"high":2000,"low":2000,"close":2000,"volume":0} for i in range(500)]
au=audit_bars(frozen)
check("artefact gele detecte (100% frozen)", au["frozen_pct"]==100.0 and classify_window(au["frozen_pct"])=="EXCLUDED_FROZEN_GT30")

print(f"\n{len(passed)} PASS / {len(failed)} FAIL")
sys.exit(1 if failed else 0)
