"""Tests V3: profil FTMO 2-Step integre au Risk Manager + telechargeur parallele (logique locale)."""
import sys, json, pathlib
sys.path.insert(0,'.')
from meta_alpha_anomaly_system.risk.risk_manager import RiskManager
passed=[]; failed=[]
def check(n,c): (passed if c else failed).append(n); print(('PASS ' if c else 'FAIL ')+n)
prof=json.loads(pathlib.Path('meta_alpha_anomaly_system/config/ftmo_2step_profile.json').read_text())
ch=prof["phases"]["challenge"]
check("regles 2-Step chargees (10/5/10/4j)", ch["profit_target_pct"]==10 and ch["max_daily_loss_pct"]==5 and ch["max_loss_pct"]==10 and ch["min_trading_days"]==4)
check("symbole FTMO toujours UNKNOWN", prof["symbol_xauusd"]["swap_long_points"] is None and "UNKNOWN" in prof["symbol_xauusd"]["status"])
rm=RiskManager({"max_daily_loss_pct":ch["max_daily_loss_pct"],"max_total_loss_pct":ch["max_loss_pct"],"max_risk_per_position_pct":1.0,"max_simultaneous_positions":3,"max_same_direction":2})
acct={"equity":100000,"balance":100000,"day_start_balance":100000,"initial_capital":100000}
check("dans les limites 2-Step: approuve", rm.check_proposal({"direction":"LONG","risk_pct":0.5},acct,[])["decision"]=="APPROVED_BY_RISK_MANAGER")
acct_loss=dict(acct, equity=94900)
check("perte jour >5% (equity sous balance00h-5%): refus", rm.check_proposal({"direction":"LONG","risk_pct":0.5},acct_loss,[])["rule"]=="DAILY_LOSS_LIMIT_REACHED")
acct_dd=dict(acct, equity=89900, day_start_balance=89900)
check("perte totale >10% statique: refus", rm.check_proposal({"direction":"LONG","risk_pct":0.5},acct_dd,[])["rule"]=="MAX_LOSS_LIMIT_REACHED")
# telechargeur: la reprise lit le journal et saute les VERIFIED (teste sur le module de planification)
from meta_alpha_anomaly_system.acquisition.dukascopy import missing_partitions, plan_partitions
plan=plan_partitions(2010,2010)
check("reprise: aucune perte de partitions planifiees", len(missing_partitions(plan,[]))==12)

# Regression ADS-003: base horaire du validateur (les ticks doivent couvrir 24h, pas 1h)
from meta_alpha_anomaly_system.data_audit.bidask import ticks_to_m1_bars as _t2m
_ticks=[{"ts_ms":h*3600000+m*60000,"bid":2000.0,"ask":2000.5} for h in (0,13,23) for m in (0,30)]
_b=_t2m(_ticks)
check("agregation M1 couvre plusieurs heures", len({b["ts_ms"]//3600000 for b in _b})==3)

# Regression ADS-003: reprise sure - un journal VERIFIED sans fichier local ne doit pas sauter la partition
import tempfile, os
from meta_alpha_anomaly_system.acquisition.dukascopy import is_complete as _ic
check("reprise sure: fichier absent malgre journal => non complet", not _ic("/tmp/fichier_inexistant_ads003.bi5", None))

print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)