"""Validation du pilote Dukascopy (janvier 2010): décodage, échelle de prix, Bid/Ask,
agrégation M1, matrices de qualité, dérives horaires descriptives 21/22/23h (définitions ADS-002 inchangées).
Sorties JSON/CSV dans le dossier donné. Aucun remplissage de trous; minutes sans tick = absentes."""
import csv, json, lzma, pathlib, statistics as st, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from meta_alpha_anomaly_system.acquisition.dukascopy import decode_bi5_ticks, file_sha256
from meta_alpha_anomaly_system.data_audit.bidask import audit_bidask, ticks_to_m1_bars

def choose_scale(sample_ticks_raw):
    for scale in (1000, 100000, 100):
        vals=[t[1]/scale for t in sample_ticks_raw[:200] if t[1]>0]
        if vals and 100 < st.median(vals) < 10000: return scale
    return None

def main(indir, outdir):
    indir, out = pathlib.Path(indir), pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    files=sorted(indir.glob("*h_ticks.bi5"))
    manifest=[]; all_ticks=[]; corrupted=0
    raw_sample=[]
    for fn in files:
        try:
            raw=fn.read_bytes(); data=lzma.decompress(raw)
            from meta_alpha_anomaly_system.acquisition.dukascopy import TICK_STRUCT
            recs=[TICK_STRUCT.unpack_from(data,o) for o in range(0,len(data)-19,20)]
            if not raw_sample: raw_sample=recs
            manifest.append({"file":fn.name,"bytes":fn.stat().st_size,"sha256":file_sha256(fn),"tick_records":len(recs),"status":"DECODED"})
        except Exception as e:
            corrupted+=1; manifest.append({"file":fn.name,"bytes":fn.stat().st_size,"sha256":"","tick_records":0,"status":f"CORRUPTED:{str(e)[:60]}"})
    scale=choose_scale(raw_sample) if raw_sample else None
    day_ms={}
    for fn in files:
        # nom: AAAA-MM-JJ-HHh_ticks.bi5 ; base jour en ms epoch UTC
        import datetime
        p=fn.name.split('-'); y,m,d=int(p[0]),int(p[1]),int(p[2]); hh=int(p[3][:2])
        base=int(datetime.datetime(y,m,d,hh,tzinfo=datetime.timezone.utc).timestamp()*1000)  # debut de l'heure (ms dans le fichier = decalage DANS l'heure)
        try: ticks=decode_bi5_ticks(fn.read_bytes(), scale, base) if scale else []
        except Exception: ticks=[]
        all_ticks+=ticks
    all_ticks.sort(key=lambda t:t["ts_ms"])
    audit=audit_bidask(all_ticks) if all_ticks else {}
    bars=ticks_to_m1_bars(all_ticks) if all_ticks else []
    # matrices qualité journalière/horaire
    days={}; hours={}
    for b in bars:
        import datetime
        dt=datetime.datetime.fromtimestamp(b["ts_ms"]/1000, datetime.timezone.utc)
        days.setdefault(dt.date().isoformat(), set()).add(b["ts_ms"]); hours.setdefault(dt.hour, set()).add(b["ts_ms"])
    day_rows=[{"date":d,"minutes_present":len(v),"status":"VALID" if len(v)>=1300 else ("PARTIALLY_VALID" if v else "MISSING")} for d,v in sorted(days.items())]
    hour_rows=[{"hour_utc":h,"minutes_present":len(v)} for h,v in sorted(hours.items())]
    # dérives descriptives 21/22/23 (H1 mid close-to-close, contiguës seulement) - définitions ADS-002
    import datetime
    h1={}
    for b in bars:
        hk=b["ts_ms"]//3600000; mid=(b["bid_c"]+b["ask_c"])/2
        if hk not in h1: h1[hk]=mid
        else: h1[hk]=mid
    drift={}
    keys=sorted(h1)
    for prev,cur in zip(keys, keys[1:]):
        if cur-prev==1:
            hr=datetime.datetime.fromtimestamp(cur*3600, datetime.timezone.utc).hour
            drift.setdefault(hr,[]).append((h1[cur]-h1[prev])/h1[prev]*1e4)
    drift_out={h:{"n":len(v),"mean_bp":round(st.mean(v),3),"median_bp":round(st.median(v),3) if v else None,
                  "sd_bp":round(st.pstdev(v),2) if len(v)>1 else None} for h,v in sorted(drift.items())}
    with open(out/"pilot_partitions_manifest.csv","w",newline="") as f:
        w=csv.DictWriter(f, fieldnames=["file","bytes","sha256","tick_records","status"]); w.writeheader(); w.writerows(manifest)
    with open(out/"pilot_daily_quality.csv","w",newline="") as f:
        w=csv.DictWriter(f, fieldnames=["date","minutes_present","status"]); w.writeheader(); w.writerows(day_rows)
    with open(out/"pilot_hourly_quality.csv","w",newline="") as f:
        w=csv.DictWriter(f, fieldnames=["hour_utc","minutes_present"]); w.writeheader(); w.writerows(hour_rows)
    summary={"files":len(files),"corrupted":corrupted,"ticks":len(all_ticks),"price_scale_chosen":scale,
             "first_tick_ms":all_ticks[0]["ts_ms"] if all_ticks else None,"last_tick_ms":all_ticks[-1]["ts_ms"] if all_ticks else None,
             "bidask_audit":audit,"m1_bars":len(bars),"days":len(day_rows),"hourly_drift_mid_bp":drift_out}
    json.dump(summary, open(out/"pilot_summary.json","w"), indent=1)
    print(json.dumps(summary)[:800])

if __name__=="__main__": main(sys.argv[1], sys.argv[2])
