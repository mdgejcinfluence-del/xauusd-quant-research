"""Parcours: Fichier Parquet OHLC -> Audit (flux) -> H1 (flux) -> Decouverte -> Bibliotheque + PDF.
Le corpus long (prix uniques) ne permet pas la qualification economique: inscrit honnetement."""
import sys, json, hashlib, pathlib
from datetime import datetime, timezone
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from meta_alpha_anomaly_system.discovery.scanners import session_drift, volatility_regimes
from meta_alpha_anomaly_system.economic_qualification.costs import qualify
from meta_alpha_anomaly_system.anomaly_library.library import write_library
from meta_alpha_anomaly_system.reporting.pdf import make_pdf

def stream_audit_and_h1(path):
    import pyarrow.parquet as pq
    f=pq.ParquetFile(path); n=0; frozen=0; dup=0; invalid=0; prev=None; seen_last=None; h1={}
    n1=n2=None
    for batch in f.iter_batches(batch_size=100000, columns=["timestamp","open","high","low","close","volume"]):
        d=batch.to_pydict()
        for ts,o,h,l,c,v in zip(d["timestamp"],d["open"],d["high"],d["low"],d["close"],d["volume"]):
            n+=1
            if ts==prev: dup+=1
            if prev is not None and ts<prev: dup+=0
            if min(o,h,l,c)<=0: invalid+=1
            if o==h==l==c: frozen+=1
            key=ts.replace(minute=0,second=0,microsecond=0,tzinfo=None)
            b=h1.get(key)
            if b is None: h1[key]={"ts":key,"open":o,"high":h,"low":l,"close":c,"volume":v or 0.0,"n":1}
            else: b["high"]=max(b["high"],h); b["low"]=min(b["low"],l); b["close"]=c; b["volume"]+=v or 0.0; b["n"]+=1
            prev=ts
            if n1 is None: n1=ts
            n2=ts
    bars=[h1[k] for k in sorted(h1)]
    audit={"n_bars":n,"duplicates":dup,"invalid_prices":invalid,"frozen":frozen,
           "frozen_pct":round(100*frozen/n,3) if n else 0.0,"first":str(n1),"last":str(n2),"gaps":"non mesures en mode flux (voir META-001 pour le corpus M1)"}
    return audit,bars

def main():
    src, outdir = sys.argv[1], pathlib.Path(sys.argv[2]); outdir.mkdir(parents=True, exist_ok=True)
    h=hashlib.sha256()
    with open(src,'rb') as fh:
        for chunk in iter(lambda: fh.read(1<<22), b""): h.update(chunk)
    data_hash=h.hexdigest()
    audit,h1=stream_audit_and_h1(src)
    cands=session_drift(h1)+volatility_regimes(h1)
    rows=[]
    for idx,c in enumerate(cands,1):
        q=qualify(False,"HISTORICAL_PROVIDER")
        rows.append({"anomaly_id":f"ANOM-{idx:06d}","name":f"{c['family']}:{c['condition']}","family":c["family"],
          "mechanism":"EXPLORATOIRE - mecanisme a documenter, aucun statut superieur","conditions":c["condition"],"timeframes":"H1 (reconstruit depuis M1, marque DERIVED)","n_obs":c["n"],
          "data_quality":"PARTIALLY_USABLE: prix uniques, pas de Bid/Ask, provenance a etablir","detection_method":"ADS-001 v1",
          "reference_hypothesis":"effet conditionnel nul","gross_effect_bp":c["effect_bp"],"net_effect_bp":"NOT_COMPUTABLE",
          "costs_profile":"HISTORICAL_PROVIDER","ci95":"","oos_result":"NON EVALUE","sensitivity":"",
          "dependencies":"NON EVALUE","failure_conditions":"a documenter","risks":"surapprentissage si selection sur cet echantillon; ne pas interpreter comme validation",
          "status":"DISCOVERED","validation_date":datetime.now(timezone.utc).date().isoformat(),"protocol_version":"ADS-001-v1",
          "data_hash":data_hash,"report_link":"ANOMALY_LIBRARY_004_PDF_CATALOGUE.pdf"})
    write_library(rows, outdir/"ANOMALY_LIBRARY_002_INITIAL_CATALOG.csv")
    write_library([], outdir/"ANOMALY_LIBRARY_003_REJECTED_CANDIDATES.csv")
    lines=["META ALPHA - Catalogue des anomalies (ADS-001, EXPLORATOIRE, non valide)"]+[f"{r['anomaly_id']} | {r['name']} | n={r['n_obs']} | brut={r['gross_effect_bp']} bp | statut=DISCOVERED | net=NOT_COMPUTABLE" for r in rows]
    make_pdf(lines, outdir/"ANOMALY_LIBRARY_004_PDF_CATALOGUE.pdf", "Catalogue anomalies ADS-001")
    json.dump({"audit":audit,"candidates":len(rows),"source":str(src),"data_hash":data_hash}, open(outdir/"pipeline_report.json","w"), indent=1, default=str)
    print(json.dumps({"audit":audit,"candidates":len(rows),"top":sorted(cands,key=lambda c:-abs(c["effect_bp"]))[:5]}))

if __name__=="__main__": main()
