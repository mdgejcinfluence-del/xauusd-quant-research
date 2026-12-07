"""Tests miroirs Python des calculs monetaires et calendaires de l'EA MQL5 (Partie 20 du mandat).
Ils valident les FORMULES (risque, volume, limites CE(S)T), pas la strategie."""
import sys, math
from datetime import datetime, timedelta, timezone
passed=[]; failed=[]
def check(n,c): (passed if c else failed).append(n); print(('PASS ' if c else 'FAIL ')+n)
# Risque 0,25% (table du mandat)
for cap, expected in [(2500,6.25),(5000,12.50),(10000,25),(25000,62.50),(50000,125),(100000,250)]:
    check(f"risque 0,25% sur {cap} = {expected}", abs(min(cap,cap)*0.25/100 - expected) < 1e-9)
# Base prudente: min(capital initial, equity)
def risk_cash(initial, equity, pct=0.25): return min(initial, equity)*pct/100
check("equity inferieure reduit le risque", risk_cash(100000, 90000)==225.0)
check("profits n'augmentent pas le risque (base plafonnee au capital)", risk_cash(100000, 130000)==250.0)
# Volume: plancher au pas, refus si le minimum impose un risque excessif
def volume_for_risk(loss_per_lot, risk, vmin, vmax, step):
    if loss_per_lot<=0 or risk<=0 or step<=0: return 0
    v=math.floor((risk/loss_per_lot)/step)*step
    v=min(v, vmax)
    return 0 if v < vmin else round(v,2)
check("volume conforme au pas", volume_for_risk(1000, 250, 0.01, 50, 0.01)==0.25)
check("volume minimum trop risque => refus (0)", volume_for_risk(100000, 250, 0.01, 50, 0.01)==0)
check("risque reel apres arrondi <= risque cible", volume_for_risk(333,250,0.01,50,0.01)*333 <= 250)
# Conversion CE(S)T: dernier dimanche de mars/octobre (regle europeenne)
def last_sunday(year, month):
    d=datetime(year, month, 31, tzinfo=timezone.utc)
    while d.weekday()!=6: d-=timedelta(days=1)
    return d.replace(hour=1)
def cet_offset_hours(utc):
    start=last_sunday(utc.year,3); end=last_sunday(utc.year,10)
    return 2 if start <= utc < end else 1
check("hiver: CET = UTC+1", cet_offset_hours(datetime(2026,1,15,12,tzinfo=timezone.utc))==1)
check("ete: CEST = UTC+2", cet_offset_hours(datetime(2026,7,15,12,tzinfo=timezone.utc))==2)
check("basculle mars: avant 01:00 UTC encore CET", cet_offset_hours(datetime(2026,3,29,0,30,tzinfo=timezone.utc))==1)
check("basculle mars: apres 01:00 UTC CEST", cet_offset_hours(datetime(2026,3,29,1,30,tzinfo=timezone.utc))==2)
check("basculle octobre: retour CET", cet_offset_hours(datetime(2026,10,25,2,30,tzinfo=timezone.utc))==1)
# Seuil journalier FTMO 2-Step: balance minuit CE(S)T - 5% du capital initial
def provider_daily_limit(day_start_balance, initial): return day_start_balance - 0.05*initial
check("seuil journalier 2-Step (100k, balance 102k) = 97k", provider_daily_limit(102000,100000)==97000)
print(f"\n{len(passed)} PASS / {len(failed)} FAIL"); sys.exit(1 if failed else 0)
