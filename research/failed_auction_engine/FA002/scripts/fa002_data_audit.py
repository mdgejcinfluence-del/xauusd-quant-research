"""FA-002 data audit: DESCRIPTIVE ONLY. No event detection, no performance.
Audits the existing XAUUSD M1 bid/ask monthly files."""
import gzip, csv, json, pathlib, statistics as st
ROOT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
files = sorted(ROOT.glob('BARS_XAUUSD_*.csv.gz'))
out = []
for f in files:
    n=0; frozen=0; days=set(); spreads=[]; gaps=0; prev=None; zero_spread=0
    first=last=None
    with gzip.open(f,'rt') as fh:
        r=csv.DictReader(fh)
        for row in r:
            n+=1; ts=row['ts']; days.add(ts[:10])
            if first is None: first=ts
            last=ts
            bo,bh,bl,bc=(float(row[k]) for k in ('bid_o','bid_h','bid_l','bid_c'))
            ac=float(row['ask_c'])
            if bo==bh==bl==bc: frozen+=1
            sp=(ac-bc)/bc*1e4
            spreads.append(sp)
            if sp<=0: zero_spread+=1
    out.append(dict(month=f.name[12:19], rows=n, days=len(days), first=first, last=last,
        frozen_pct=round(100*frozen/max(n,1),2),
        spread_med_bp=round(st.median(spreads),3) if spreads else None,
        spread_p90_bp=round(sorted(spreads)[int(.9*len(spreads))],3) if spreads else None,
        zero_spread=zero_spread))
res=dict(files=[o['month'] for o in out], total_rows=sum(o['rows'] for o in out), per_month=out)
pathlib.Path('research/failed_auction_engine/FA002/results/data_audit.json').write_text(json.dumps(res,indent=1))
print(res['total_rows'], res['files'])
for o in out: print(o)
