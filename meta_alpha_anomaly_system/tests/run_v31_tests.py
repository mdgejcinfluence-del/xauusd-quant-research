"""Tests V3.1: detection d'echelle de prix et frontieres de week-end."""
import sys
sys.path.insert(0,'.')
from meta_alpha_anomaly_system.acquisition.verify_reference import evaluate_scale, weekend_boundaries, compare_weekend_boundaries
passed=[]; failed=[]
def check(n,c): (passed if c else failed).append(n); print(('PASS ' if c else 'FAIL ')+n)
ref=[1100.0+i*0.01 for i in range(500)]
good=[(r, r) for r in ref]; bad=[(r*10, r) for r in ref]; bad2=[(r/100, r) for r in ref]  # prix deja convertis par chaque diviseur candidat, comme l appelant
v=evaluate_scale({1000:good,100:bad,100000:bad2})
check("bonne echelle verifiee (ecart ~0, alternatives enormes)", v["verdict"]=="PRICE_SCALE_VERIFIED" and v["chosen_scale"]==1000)
v2=evaluate_scale({1000:[(r*1000*1.05, r) for r in ref]})
check("ecart de 5% partout => non verifie", v2["verdict"]=="PRICE_SCALE_UNVERIFIED")
v3=evaluate_scale({1000:[(1100.0,1100.0)]*10})
check("trop peu d'appariements => non verifie", v3["verdict"]=="PRICE_SCALE_UNVERIFIED")
# week-end: fermeture vendredi 21:00 UTC, reprise dimanche 22:00 UTC (ms depuis un epoch arbitraire)
fri=21*3600000; sun=fri+49*3600000
ticks=list(range(0,fri,60000))+list(range(sun,sun+3600000,60000))
b=weekend_boundaries(ticks)
check("plus longue interruption = week-end", b==(fri-60000, sun))
cmp=compare_weekend_boundaries(ticks, ticks)
check("frontieres identiques => fuseau coherent", cmp["status"]=="TIMEZONE_CONSISTENT_UTC")
shifted=[t+5*3600000 for t in ticks]
check("decalage de 5h detecte", compare_weekend_boundaries(shifted, ticks)["status"]=="TIMEZONE_UNVERIFIED")
# Classification des erreurs: un 404 ne doit pas etre retrye (cadence)
import inspect
from meta_alpha_anomaly_system.acquisition import download_dukascopy as _dl
check("404 classe sans retry dans le telechargeur", "ABSENT_NO_DATA" in inspect.getsource(_dl._fetch_one))

from meta_alpha_anomaly_system.acquisition.verify_reference import minute_presence_shift_test
mins=list(range(0, 30*24*3600000, 60000))
r=minute_presence_shift_test(mins, mins)
check("presence sans decalage => UTC coherent", r["status"]=="TIMEZONE_CONSISTENT_UTC" and r["best_shift_hours"]==0)
r2=minute_presence_shift_test([m+3600000 for m in mins], mins)
check("presence decalee d'1h detectee", r2["status"]=="TIMEZONE_UNVERIFIED" and r2["best_shift_hours"]==-1)

print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)
