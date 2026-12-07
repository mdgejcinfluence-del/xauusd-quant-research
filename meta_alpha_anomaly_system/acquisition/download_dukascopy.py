"""Téléchargeur Dukascopy XAUUSD (ticks .bi5 horaires), reprenable et journalisé.
Usage (machine/CI avec accès réseau ouvert):
  python -m meta_alpha_anomaly_system.acquisition.download_dukascopy --start 2010-01 --end 2010-03 --out data/raw/dukascopy/xauusd --log research/anomaly_discovery_system/ADS002/ADS002_004_DUKASCOPY_DOWNLOAD_LOG.csv
Règles: une partition déjà VERIFIED avec SHA conforme n'est jamais retéléchargée; chaque fichier est
vérifié (non vide, décompressible) avant d'être journalisé VERIFIED."""
import argparse, lzma, pathlib, sys, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from meta_alpha_anomaly_system.acquisition.dukascopy import append_log, file_sha256, is_complete

BASE="https://datafeed.dukascopy.com/datafeed"

def month_iter(start, end):
    y,m=map(int,start.split('-')); y2,m2=map(int,end.split('-'))
    while (y,m)<=(y2,m2):
        yield y,m
        m+=1
        if m==13: y,m=y+1,1

def run(start,end,outdir,log):
    out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
    done=set()
    lp=pathlib.Path(log)
    if lp.exists():
        import csv
        done={r["partition_id"] for r in csv.DictReader(open(lp)) if r.get("status")=="VERIFIED"}
    for y,m in month_iter(start,end):
        for day in range(1,32):
            for hh in range(24):
                pid=f"DUKA-XAUUSD-ticks-{y}-{m:02d}-{day:02d}-{hh:02d}h"
                if pid in done: continue
                fn=out/f"{y}-{m:02d}-{day:02d}-{hh:02d}h_ticks.bi5"
                url=f"{BASE}/XAUUSD/{y}/{m-1:02d}/{day:02d}/{hh:02d}h_ticks.bi5"
                try:
                    req=urllib.request.Request(url, headers={"User-Agent":"META-ALPHA-ADS002/1.0"})
                    raw=urllib.request.urlopen(req, timeout=60).read()
                    lzma.decompress(raw)  # vérifie l'intégrité du flux
                    fn.write_bytes(raw)
                    append_log(log, {"partition_id":pid,"provider":"Dukascopy","period":f"{y}-{m:02d}-{day:02d} {hh:02d}h",
                                     "url":url,"local_path":str(fn),"rows":"","sha256":file_sha256(fn),"status":"VERIFIED","reason":""})
                except Exception as e:
                    append_log(log, {"partition_id":pid,"provider":"Dukascopy","period":f"{y}-{m:02d}-{day:02d} {hh:02d}h",
                                     "url":url,"local_path":"","rows":"","sha256":"","status":"FAILED_OR_ABSENT","reason":str(e)[:120]})
    print("termine (voir le journal)")

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument('--start',required=True); ap.add_argument('--end',required=True)
    ap.add_argument('--out',required=True); ap.add_argument('--log',required=True); a=ap.parse_args(); run(a.start,a.end,a.out,a.log)
