"""Tests d'acceptation ADS-002 (s'ajoutent aux 22 d'ADS-001, conservés). Synthétiques isolés."""
import sys, lzma, struct, hashlib, pathlib
sys.path.insert(0,'.')
from meta_alpha_anomaly_system.acquisition.dukascopy import plan_partitions, is_complete, decode_bi5_ticks, missing_partitions, TICK_STRUCT, file_sha256
from meta_alpha_anomaly_system.data_audit.bidask import audit_bidask, ticks_to_m1_bars
from meta_alpha_anomaly_system.economic_qualification.costs import qualify, PROFILES
passed=[]; failed=[]
def check(name,cond):
    (passed if cond else failed).append(name); print(('PASS ' if cond else 'FAIL ')+name)
# Acquisition: plan de reprise
plan=plan_partitions(2010,2010)
check("plan 12 partitions mensuelles", len(plan)==12)
log=[{"partition_id":plan[0]["partition_id"],"status":"VERIFIED"}]
check("reprise: partitions manquantes detectees", len(missing_partitions(plan,log))==11)
# Fichier incomplet / hash
import tempfile, os
with tempfile.NamedTemporaryFile(delete=False) as tf: tf.write(b"abc"); tmp=tf.name
check("hash verifie", is_complete(tmp, hashlib.sha256(b"abc").hexdigest()))
check("hash errone refuse", not is_complete(tmp, "0"*64))
check("fichier vide refuse", not is_complete(tmp+".nope"))
os.unlink(tmp)
# Décodage .bi5 synthétique (format documenté, échelle passée explicitement)
rec=TICK_STRUCT.pack(1500, 2000500, 2000300, 1.0, 1.0)+TICK_STRUCT.pack(2500, 2000600, 2000400, 2.0, 2.0)
ticks=decode_bi5_ticks(lzma.compress(rec), price_scale=1000, day_start_ms=0)
check("decode ticks bi5: bid<=ask et echelle appliquee", len(ticks)==2 and ticks[0]["bid"]==2000.3 and ticks[0]["ask"]==2000.5)
bars=ticks_to_m1_bars(ticks)
check("ticks->M1 Bid/Ask separes", len(bars)==1 and bars[0]["bid_c"]==2000.4 and bars[0]["ask_c"]==2000.6 and bars[0]["tick_count"]==2)
# Bid/Ask audit
a=audit_bidask([{"bid":100,"ask":100.2},{"bid":100,"ask":99.9},{"bid":-1,"ask":1},{"bid":100,"ask":130}])
check("spread negatif detecte", a["negative_spread"]==1)
check("prix invalide detecte", a["invalid_prices"]==1)
check("spread extreme detecte", a["extreme_spread_gt200bp"]==1)
# Gouvernance coûts: FTMO n'hérite d'aucun coût HFM
check("FTMO sans valeurs heritees HFM", all(PROFILES["FTMO_TARGET"].get(k) is None for k in ("swap_long_points","commission_per_lot","spread")))
check("FTMO toujours NOT_COMPUTABLE", qualify(True,"FTMO_TARGET",nights=1)["status"]=="NOT_COMPUTABLE")
print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)
