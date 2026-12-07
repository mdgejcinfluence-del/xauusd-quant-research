"""Tests du mandat autonome V2: environnements, indicateurs, coordination, Risk Manager, portefeuille.
Synthetiques isoles uniquement."""
import sys
sys.path.insert(0,'.')
from meta_alpha_anomaly_system.environments.mapping import causal_volatility_labels, causal_trend_labels, map_environments
from meta_alpha_anomaly_system.indicators.framework import RealizedVolatility, CompressionRatio, validate_causality, conditional_contribution
from meta_alpha_anomaly_system.coordination.gemini_adapter import DeterministicCoordinator, SafeModeCoordinator, GeminiCoordinator, validate_engine_report
from meta_alpha_anomaly_system.risk.risk_manager import RiskManager
from meta_alpha_anomaly_system.portfolio.orchestrator import ObservationOrchestrator, co_signal_matrix
passed=[]; failed=[]
def check(n,c): (passed if c else failed).append(n); print(('PASS ' if c else 'FAIL ')+n)
import random
rng=random.Random(3); rets=[rng.gauss(0,3) for _ in range(200)]
labs=causal_volatility_labels(rets)
check("labels causals: debut non etiquete", labs[10] is None and labs[100] is not None)
check("labels volatilite dans l'ensemble attendu", set(x for x in labs if x) <= {"low_vol","mid_vol","high_vol"})
try:
    map_environments([{"env":{"variable_surprise":"x"},"return_bp":1.0}], declared_variables=["volatility"]); check("variable non declaree rejetee", False)
except ValueError: check("variable non declaree rejetee (anti-peche code)", True)
obs=[{"env":{"volatility":labs[i]},"return_bp":rets[i]} for i in range(len(rets)) if labs[i]]
m=map_environments(obs, declared_variables=["volatility"], min_n=10)
check("cartographie produite avec statuts", all("status" in v for var in m.values() for v in var.values()))
m2=map_environments(obs[:5], declared_variables=["volatility"], min_n=30)
check("petit n => INSUFFICIENT_DATA", all(v["status"]=="INSUFFICIENT_DATA" for v in m2["volatility"].values()))
closes=[100+i*0.1 for i in range(60)]
check("tendance causale montee", causal_trend_labels(closes)[-1]=="uptrend")
rv=RealizedVolatility(20)
check("indicateur causal (invariance au futur)", validate_causality(rv, rets))
check("compression calculee", CompressionRatio().compute(rets) is not None)
rep=lambda eid,act,dir: {"engine_id":eid,"anomaly_id":"ANOM-000001","action":act,"direction":dir,"conditions":{},"evidence":{}}
check("rapport moteur valide", validate_engine_report(rep("E1","SIGNAL","LONG")))
co=DeterministicCoordinator()
check("conflit directionnel => abstention coordonnee", co.coordinate([rep("E1","SIGNAL","LONG"),rep("E2","SIGNAL","SHORT")],"OK")["decision"]=="ABSTAIN")
check("pas de conflit => transmission au Risk Manager (jamais autorisation)", co.coordinate([rep("E1","SIGNAL","LONG")],"OK")["decision"]=="FORWARD_TO_RISK_MANAGER")
check("mode securise abstient toujours", SafeModeCoordinator().coordinate([rep("E1","SIGNAL","LONG")],"OK")["decision"]=="ABSTAIN")
g=GeminiCoordinator()
check("Gemini sans cle => repli securise, aucun appel", g.coordinate([rep("E1","SIGNAL","LONG")],"OK")["decision"]=="ABSTAIN")
prof={"max_daily_loss_pct":5,"max_total_loss_pct":10,"max_risk_per_position_pct":1,"max_simultaneous_positions":2,"max_same_direction":1}
rm=RiskManager(prof); acct={"equity":100000,"balance":100000,"day_start_balance":100000,"initial_capital":100000}
check("risque conforme approuve par le RM seul", rm.check_proposal({"direction":"LONG","risk_pct":0.5},acct,[])["decision"]=="APPROVED_BY_RISK_MANAGER")
check("risque excessif refuse", rm.check_proposal({"direction":"LONG","risk_pct":2},acct,[])["rule"]=="POSITION_RISK_EXCEEDS_LIMIT")
check("etat de compte manquant => refus securise", rm.check_proposal({"direction":"LONG","risk_pct":0.5},{"equity":None,"balance":None,"day_start_balance":100000,"initial_capital":100000},[])["decision"]=="REFUSED")
rm_unknown=RiskManager({"max_daily_loss_pct":None,"max_total_loss_pct":None})
check("limites inconnues (FTMO non documente) => refus securise", rm_unknown.check_proposal({"direction":"LONG","risk_pct":0.5},acct,[])["rule"]=="LIMITS_UNKNOWN_SAFE_REFUSAL")
rm.trigger_emergency_stop()
check("arret d'urgence bloque tout", rm.check_proposal({"direction":"LONG","risk_pct":0.1},acct,[])["rule"]=="EMERGENCY_STOP")
try:
    rm.reset_emergency_stop(); check("reset sans autorisation refuse", False)
except PermissionError: check("reset sans autorisation refuse", True)
orch=ObservationOrchestrator(DeterministicCoordinator(), RiskManager(prof))
r1=rep("E1","SIGNAL","LONG"); r1["risk_pct"]=0.5; e=orch.step([r1], acct, [])
check("orchestrateur observation: journal sans execution", e["risk_decisions"] and e["risk_decisions"][0]["decision"]=="APPROVED_BY_RISK_MANAGER" and len(orch.journal)==1)
check("matrice de co-signaux", co_signal_matrix({"A":[True,True,False],"B":[True,False,False]})["A|B"]==round(1/3,3))
print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)
