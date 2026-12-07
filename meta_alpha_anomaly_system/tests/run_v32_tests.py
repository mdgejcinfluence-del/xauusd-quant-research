"""Tests V3.2: scenarios Risk Manager FTMO 2-Step (extrêmes, contradictoires, dégradés) + orchestrateur."""
import sys, json, pathlib
sys.path.insert(0,'.')
from meta_alpha_anomaly_system.risk.risk_manager import RiskManager
from meta_alpha_anomaly_system.coordination.gemini_adapter import DeterministicCoordinator, validate_engine_report
from meta_alpha_anomaly_system.portfolio.orchestrator import ObservationOrchestrator
passed=[]; failed=[]
def check(n,c): (passed if c else failed).append(n); print(('PASS ' if c else 'FAIL ')+n)
prof=json.loads(pathlib.Path('meta_alpha_anomaly_system/config/ftmo_2step_profile.json').read_text())["phases"]["verification"]
rm=RiskManager({"max_daily_loss_pct":prof["max_daily_loss_pct"],"max_total_loss_pct":prof["max_loss_pct"],"max_risk_per_position_pct":0.5,"max_simultaneous_positions":2,"max_same_direction":1})
acct={"equity":100000,"balance":100000,"day_start_balance":100000,"initial_capital":100000}
# Scénario extrême: journée à -4,9% (dans la limite) puis proposition -> approuvée mais à -5,0% refusée
a1=dict(acct, equity=95100, day_start_balance=100000)
check("a -4,9% du jour: encore autorise (limite 5%)", rm.check_proposal({"direction":"LONG","risk_pct":0.4},a1,[])["decision"]=="APPROVED_BY_RISK_MANAGER")
a2=dict(acct, equity=95000, day_start_balance=100000)
check("a -5,0% du jour: refuse", rm.check_proposal({"direction":"LONG","risk_pct":0.4},a2,[])["rule"]=="DAILY_LOSS_LIMIT_REACHED")
# Contradictoire: exposition directionnelle déjà au maximum
pos=[{"direction":"LONG"}]
check("meme direction au maximum: refuse", rm.check_proposal({"direction":"LONG","risk_pct":0.4},acct,pos)["rule"]=="DIRECTIONAL_EXPOSURE_LIMIT")
check("direction opposee dans les limites: approuve", rm.check_proposal({"direction":"SHORT","risk_pct":0.4},acct,pos)["decision"]=="APPROVED_BY_RISK_MANAGER")
# Dégradé: equity exactement au plancher statique -10%
a3=dict(acct, equity=90000, day_start_balance=90000)
check("au plancher -10%: refuse", rm.check_proposal({"direction":"LONG","risk_pct":0.1},a3,[])["rule"]=="MAX_LOSS_LIMIT_REACHED")
# Orchestrateur: un rapport incomplet doit être rejeté avant coordination
orch=ObservationOrchestrator(DeterministicCoordinator(), rm)
try:
    orch.step([{"engine_id":"E1"}], acct, []); check("rapport moteur incomplet rejete", False)
except ValueError: check("rapport moteur incomplet rejete avant coordination", True)
print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)
