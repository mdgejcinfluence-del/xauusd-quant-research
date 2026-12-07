"""Vérification mensuelle: échelle de prix (recoupement indépendant) + fuseau (frontières de week-end).
Usage: python -m meta_alpha_anomaly_system.acquisition.month_verification <duka_dir> <ref_parquet_junction> <AAAA-MM> <outdir>
La référence (corpus B) est un fichier indépendant dont l'horloge UTC a été établie (ER-002);
sa provenance inconnue est déclarée: le recoupement prouve la cohérence des prix/horaires, pas la provenance."""
import json, lzma, pathlib, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from meta_alpha_anomaly_system.acquisition.dukascopy import TICK_STRUCT
from meta_alpha_anomaly_system.acquisition.verify_reference import evaluate_scale, compare_weekend_boundaries, minute_presence_shift_test, scale_candidates

def load_duka_raw(indir):
    recs=[]
    for fn in sorted(pathlib.Path(indir).glob("*h_ticks.bi5")):
        p=fn.name.split('-'); y,m,d=int(p[0]),int(p[1]),int(p[2]); hh=int(p[3][:2])
        base=int(datetime.datetime(y,m,d,hh,tzinfo=datetime.timezone.utc).timestamp()*1000)
        try: data=lzma.decompress(fn.read_bytes())
        except Exception: continue
        for o in range(0,len(data)-19,20):
            ms,ask,bid,va,vb=TICK_STRUCT.unpack_from(data,o)
            recs.append((base+ms,ask,bid))
    recs.sort()
    return recs

def load_ref_minutes(parquet_path, ym):
    import pyarrow.parquet as pq
    f=pq.ParquetFile(parquet_path); out={}
    for batch in f.iter_batches(batch_size=100000, columns=["timestamp","close"]):
        dd=batch.to_pydict()
        for ts,c in zip(dd["timestamp"],dd["close"]):
            if ts.strftime("%Y-%m")==ym: out[int(ts.timestamp()*1000)//60000*60000]=c
    return out

def main():
    indir, refp, ym, outdir = sys.argv[1], sys.argv[2], sys.argv[3], pathlib.Path(sys.argv[4])
    outdir.mkdir(parents=True, exist_ok=True)
    recs=load_duka_raw(indir); ref=load_ref_minutes(refp, ym)
    pairs={s:[] for s in scale_candidates()}
    minute_mid={}
    for ts,ask,bid in recs: minute_mid[ts//60000*60000]=(ask+bid)/2
    for minute,mid in minute_mid.items():
        if minute in ref:
            for s in scale_candidates(): pairs[s].append((mid/s, ref[minute]))
    scale_result=evaluate_scale(pairs)
    tz=minute_presence_shift_test(sorted(minute_mid.keys()), sorted(ref.keys()))
    tz["weekend_check_legacy"]=compare_weekend_boundaries([r[0] for r in recs], sorted(ref.keys()))
    result={"month":ym,"duka_ticks":len(recs),"ref_minutes":len(ref),"matched_minutes":len([1 for k in minute_mid if k in ref]),
            "scale":scale_result,"timezone":tz,
            "reference":"corpus B (fichier independant, horloge UTC etablie ER-002, provenance inconnue declaree)"}
    json.dump(result, open(outdir/f"verification_{ym}.json","w"), indent=1)
    print(json.dumps(result)[:1000])

if __name__=="__main__": main()
