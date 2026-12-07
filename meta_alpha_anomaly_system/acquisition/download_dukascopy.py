"""Téléchargeur Dukascopy XAUUSD (ticks .bi5 horaires), reprenable et journalisé.
Usage (machine/CI avec accès réseau ouvert):
  python -m meta_alpha_anomaly_system.acquisition.download_dukascopy --start 2010-01 --end 2010-03 --out data/raw/dukascopy/xauusd --log research/anomaly_discovery_system/ADS002/ADS002_004_DUKASCOPY_DOWNLOAD_LOG.csv
Règles: une partition déjà VERIFIED avec SHA conforme n'est jamais retéléchargée; chaque fichier est
vérifié (non vide, décompressible) avant d'être journalisé VERIFIED."""
import argparse, lzma, pathlib, sys, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from meta_alpha_anomaly_system.acquisition.dukascopy import append_log, file_sha256, is_complete, is_complete

BASE="https://datafeed.dukascopy.com/datafeed"

def month_iter(start, end):
    y,m=map(int,start.split('-')); y2,m2=map(int,end.split('-'))
    while (y,m)<=(y2,m2):
        yield y,m
        m+=1
        if m==13: y,m=y+1,1

def _fetch_one(args):
    pid,url,fn,log = args
    import urllib.request, lzma, time
    last=None
    for attempt in range(5):
        # 404 = partition reellement absente chez le fournisseur: aucun retry (correctif V3.1:
        # retryer les absences legitimes coutait des minutes par partition et saturait le job).
        try:
            req=urllib.request.Request(url, headers={"User-Agent":"META-ALPHA-ADS003/1.3"})
            raw=urllib.request.urlopen(req, timeout=30).read()
            lzma.decompress(raw)
            pathlib.Path(fn).write_bytes(raw)
            return {"partition_id":pid,"provider":"Dukascopy","period":pid,"url":url,"local_path":str(fn),"rows":"","sha256":file_sha256(fn),"status":"VERIFIED","reason":""}
        except Exception as e:
            last=e
            if "404" in str(e):
                return {"partition_id":pid,"provider":"Dukascopy","period":pid,"url":url,"local_path":"","rows":"","sha256":"","status":"ABSENT_NO_DATA","reason":"HTTP 404 (aucune donnee fournisseur pour cette heure)"}
            # Backoff progressif avec jitter: les 503/timeouts du serveur imposent une cadence moderee.
            import random
            time.sleep(min(30, 2**attempt) + random.uniform(0,1))
    return {"partition_id":pid,"provider":"Dukascopy","period":pid,"url":url,"local_path":"","rows":"","sha256":"","status":"FAILED_OR_ABSENT","reason":str(last)[:120]}

def run(start,end,outdir,log,workers=1,only_days=None):
    out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
    done={}
    lp=pathlib.Path(log)
    if lp.exists():
        import csv
        for r in csv.DictReader(open(lp)):
            if r.get("status")=="VERIFIED": done[r["partition_id"]]=r.get("sha256","")
    # Reprise SURE: une partition n'est sautee que si le fichier local existe ET son SHA correspond au journal.
    # (Correctif ADS-003: un journal commis sans les fichiers, sur runner ephemere, ne doit pas faire croire a une presence.)
    tasks=[]
    for y,m in month_iter(start,end):
        days = only_days if only_days else range(1,32)
        for day in days:
            for hh in range(24):
                pid=f"DUKA-XAUUSD-ticks-{y}-{m:02d}-{day:02d}-{hh:02d}h"
                fn=out/f"{y}-{m:02d}-{day:02d}-{hh:02d}h_ticks.bi5"
                if pid in done and is_complete(fn, done[pid] or None): continue
                url=f"{BASE}/XAUUSD/{y}/{m-1:02d}/{day:02d}/{hh:02d}h_ticks.bi5"
                tasks.append((pid,url,str(fn),log))
    if workers>1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for row in ex.map(_fetch_one, tasks): append_log(log, row)
    else:
        for t in tasks: append_log(log, _fetch_one(t))
    print(f"termine: {len(tasks)} partitions tentees (voir le journal)")

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument('--start',required=True); ap.add_argument('--end',required=True)
    ap.add_argument('--out',required=True); ap.add_argument('--log',required=True)
    ap.add_argument('--workers',type=int,default=1); ap.add_argument('--days',default='')
    a=ap.parse_args(); run(a.start,a.end,a.out,a.log,workers=a.workers,only_days=[int(x) for x in a.days.split(',') if x] or None)
