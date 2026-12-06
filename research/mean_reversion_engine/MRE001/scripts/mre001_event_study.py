"""MRE-001 event study. Executes EXACTLY MRE001_PREREGISTRATION.md (registered
seq 798 before computation). Pure stdlib, deterministic."""
import gzip, csv, json, pathlib, sys, hashlib, random, math, statistics as st
from datetime import datetime
sys.path.insert(0, 'research/volatility_expansion_engine/VEX006')
from vex.engine import VexEngine

CFG = json.loads(pathlib.Path('research/mean_reversion_engine/MRE001/config/mre001_config.json').read_text())
ROOT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
OUT = pathlib.Path('research/mean_reversion_engine/MRE001/results'); OUT.mkdir(parents=True, exist_ok=True)
RB = CFG['reference_bars']; VP = CFG['vol_prior_bars']; HBARS=[h//5 for h in CFG['horizons_minutes']]

def load_m5():
    bars=[]
    for f in sorted(ROOT.glob('BARS_XAUUSD_*.csv.gz')):
        groups={}
        with gzip.open(f,'rt') as fh:
            for row in csv.DictReader(fh):
                ts=datetime.fromisoformat(row['ts']); key=ts.replace(minute=ts.minute//5*5, second=0)
                groups.setdefault(key,[]).append(row)
        for ts in sorted(groups):
            rows=groups[ts]
            if len(rows)<3: continue
            def ohlc(p):
                v=[(float(r[p+'_o']),float(r[p+'_h']),float(r[p+'_l']),float(r[p+'_c'])) for r in rows]
                return v[0][0],max(x[1] for x in v),min(x[2] for x in v),v[-1][3]
            bo,bh,bl,bc=ohlc('bid'); ao,ah,al,ac=ohlc('ask')
            bars.append(dict(ts=ts,bo=bo,bh=bh,bl=bl,bc=bc,ao=ao,ah=ah,al=al,ac=ac,
                             mid_c=(bc+ac)/2, spread_bp=(ac-bc)/bc*1e4, file=f.name))
    bars.sort(key=lambda b:b['ts']); seg=0
    for i,b in enumerate(bars):
        if i and (b['ts']-bars[i-1]['ts']).total_seconds()>CFG['max_gap_minutes']*60: seg+=1
        b['seg']=seg; b['idx']=i
        b['lr']=math.log(b['mid_c']/bars[i-1]['mid_c']) if i and bars[i-1]['mid_c']>0 and b['seg']==bars[i-1]['seg'] else None
    return bars

def session_of(ts):
    h=ts.hour
    for name,(a,b) in {'asie':(0,7),'europe':(7,12),'chevauchement':(12,17),'amerique':(17,21),'nuit':(21,24)}.items():
        if a<=h<b: return name
    return 'nuit'
def sample_of(ts):
    d=ts.strftime('%Y-%m'); return 'DEV' if d<='2023-12' else ('VAL' if d<='2024-04' else 'OOS')

def compute_z(bars):
    out={}
    for t in range(len(bars)):
        if t<RB: continue
        seg=bars[t]['seg']; prior=bars[t-RB:t]
        if any(b['seg']!=seg for b in prior): continue
        rets=[b['lr'] for b in prior]
        if any(r is None for r in rets): continue
        sigma=math.sqrt(sum(r*r for r in rets))*1e4
        if sigma<=0: continue
        ref=sum(b['mid_c'] for b in prior)/RB
        dev=(bars[t]['mid_c']-ref)/ref*1e4
        out[t]=dict(z=dev/sigma, dev_bp=dev, sigma_bp=sigma, ref=ref,
                    frozen_share=sum(1 for r in rets if r==0)/len(rets))
    return out

def detect(bars, zs, lo, hi=None):
    evs=[]; last=-10**9
    for t in sorted(zs):
        z=abs(zs[t]['z'])
        if not (z>=lo and (hi is None or z<hi)): continue
        if t-last<=CFG['refractory_bars']: continue
        evs.append(dict(detect_idx=t, detect_ts=bars[t]['ts'], **zs[t])); last=t
    return evs

def measure(bars, ev, kind):
    j=ev['detect_idx']; up_dev = ev['dev_bp']>0; short = up_dev
    if j+1>=len(bars) or bars[j+1]['seg']!=bars[j]['seg']: return None
    e=bars[j+1]; entry_exec=e['bo'] if short else e['ao']; entry_mid=(e['bo']+e['ao'])/2
    if entry_exec<=0: return None
    r=dict(kind=kind, detect_ts=ev['detect_ts'].isoformat(), direction='down_dev' if not up_dev else 'up_dev',
           z=round(ev['z'],3), dev_bp=round(ev['dev_bp'],3), sigma_bp=round(ev['sigma_bp'],3),
           frozen_share=ev['frozen_share'], session=session_of(ev['detect_ts']),
           sample=sample_of(ev['detect_ts']), spread_det=bars[j]['spread_bp'], entry_ts=e['ts'].isoformat())
    ref=ev['ref']; path=[x for x in bars[j+1:j+25] if x['seg']==bars[j]['seg']]
    inv_level = bars[j]['mid_c'] + (1 if up_dev else -1)*bars[j]['mid_c']*ev['sigma_bp']/1e4
    r['returned_to_ref120']=any((x['mid_c']<=ref) if up_dev else (x['mid_c']>=ref) for x in path) if path else None
    r['invalidated120']=any((x['mid_c']>=inv_level) if up_dev else (x['mid_c']<=inv_level) for x in path) if path else None
    tt=[x['ts'] for x in path if ((x['mid_c']<=ref) if up_dev else (x['mid_c']>=ref))]
    r['minutes_to_ref']=int((tt[0]-e['ts']).total_seconds()//60)+5 if tt else None
    for h,hb in zip(CFG['horizons_minutes'], HBARS):
        if j+hb>=len(bars) or bars[j+hb]['seg']!=bars[j]['seg']:
            r[f'net{h}']=None; continue
        pth=bars[j+1:j+hb+1]; last=pth[-1]
        if short:
            net=(entry_exec-last['ac'])/entry_exec*1e4; gross=(entry_mid-last['mid_c'])/entry_mid*1e4
            mfe=(entry_exec-min(x['bl'] for x in pth))/entry_exec*1e4; mae=(entry_exec-max(x['ah'] for x in pth))/entry_exec*1e4
        else:
            net=(last['bc']-entry_exec)/entry_exec*1e4; gross=(last['mid_c']-entry_mid)/entry_mid*1e4
            mfe=(max(x['bh'] for x in pth)-entry_exec)/entry_exec*1e4; mae=(min(x['al'] for x in pth)-entry_exec)/entry_exec*1e4
        r[f'net{h}']=round(net,3); r[f'gross{h}']=round(gross,3); r[f'mfe{h}']=round(mfe,3); r[f'mae{h}']=round(mae,3)
    return r

def q(vals,p):
    v=sorted(vals); return v[min(len(v)-1,max(0,int(p*len(v))))] if v else None
def cluster_ci(rows,key='net120'):
    by={}
    for r in rows:
        if r.get(key) is not None: by.setdefault(r['detect_ts'][:10],[]).append(r[key])
    days=sorted(by)
    if len(days)<10: return [None,None]
    rng=random.Random(CFG['bootstrap']['seed']); meds=[]
    for _ in range(CFG['bootstrap']['draws']):
        vals=[]
        for _ in range(len(days)): vals+=by[days[rng.randrange(len(days))]]
        meds.append(st.median(vals))
    meds.sort(); return [round(meds[int(.025*len(meds))],3), round(meds[int(.975*len(meds))],3)]
def stats(rows,key='net120'):
    v=[r[key] for r in rows if r.get(key) is not None]
    if not v: return dict(n=0)
    return dict(n=len(v), median=round(st.median(v),3), ci95_cluster=cluster_ci(rows,key),
                q10=round(q(v,.1),3), q25=round(q(v,.25),3), q75=round(q(v,.75),3), q90=round(q(v,.9),3),
                share_pos=round(sum(1 for x in v if x>0)/len(v),3))

def main():
    bars=load_m5(); zs=compute_z(bars)
    events=detect(bars,zs,CFG['z_threshold'])
    controls_raw=detect(bars,zs,CFG['control_z_range'][0],CFG['control_z_range'][1])
    ev_idx=sorted(e['detect_idx'] for e in events)
    import bisect
    # matched controls (preregistered): same sample+session, nearest sigma, no reuse, >=24 bars from any MRE event
    pools={}
    for c in controls_raw:
        k=bisect.bisect_left(ev_idx,c['detect_idx'])
        near=(k<len(ev_idx) and abs(ev_idx[k]-c['detect_idx'])<=24) or (k>0 and abs(ev_idx[k-1]-c['detect_idx'])<=24)
        if near: continue
        pools.setdefault((sample_of(c['detect_ts']), session_of(c['detect_ts'])), []).append(c)
    for k in pools: pools[k].sort(key=lambda c: c['sigma_bp'])
    used=set(); controls=[]
    for ev in events:
        pool=pools.get((sample_of(ev['detect_ts']), session_of(ev['detect_ts'])), [])
        sig=[c['sigma_bp'] for c in pool]; pos=bisect.bisect_left(sig, ev['sigma_bp']); found=None
        for step in range(0,400):
            for cp in (pos+step, pos-step):
                if 0<=cp<len(pool) and pool[cp]['detect_idx'] not in used: found=pool[cp]; break
            if found: break
        if found: used.add(found['detect_idx']); controls.append(found)
    ev_r=[m for m in (measure(bars,e,'mre') for e in events) if m]
    ct_r=[m for m in (measure(bars,e,'control') for e in controls) if m]
    # IC-002 overlap (declared comparison, timestamps from published IC-002 file)
    ic_ts=[]
    icp=pathlib.Path('research/impulse_continuation_engine/IC002/results/ic002_events_impulses.csv')
    if icp.exists():
        for row in csv.DictReader(open(icp)): ic_ts.append(datetime.fromisoformat(row['detect_ts']))
    ic_ts.sort()
    for r in ev_r:
        t=datetime.fromisoformat(r['detect_ts']); k=bisect.bisect_left(ic_ts,t)
        near=False
        for kk in (k-1,k):
            if 0<=kk<len(ic_ts) and abs((ic_ts[kk]-t).total_seconds())<=3600: near=True
        r['ic_overlap']=near
    # VEX labels
    vex_state={}; eng=VexEngine(); by_file={}
    for b in bars: by_file.setdefault(b['file'],[]).append(b)
    for fname,fb in by_file.items():
        rows=[dict(ts=b['ts'],bid_c=b['bc'],ask_c=b['ac'],bid_o=b['bo'],bid_h=b['bh'],bid_l=b['bl'],ask_o=b['ao'],ask_h=b['ah'],ask_l=b['al']) for b in fb]
        res=eng.run(rows)
        for b,s in zip(fb,res['states']): vex_state[b['ts']]=s
    EXP={'TRANSITION','EXPANSION','EXPANSION_MATURE'}
    for r in ev_r: r['vex_expansion']=vex_state.get(datetime.fromisoformat(r['detect_ts'])) in EXP
    for rows,name in ((ev_r,'mre001_events.csv'),(ct_r,'mre001_controls.csv')):
        keys=sorted({k for r in rows for k in r})
        with open(OUT/name,'w',newline='') as fh:
            wtr=csv.DictWriter(fh,fieldnames=keys); wtr.writeheader()
            for r in rows: wtr.writerow({k:r.get(k) for k in keys})
    oos=[r for r in ev_r if r['sample']=='OOS']; oos_c=[r for r in ct_r if r['sample']=='OOS']
    summary=dict(bars_m5=len(bars), eligible=len(zs),
        events=dict(total=len(events), measured=len(ev_r), by_sample={s:sum(1 for r in ev_r if r['sample']==s) for s in ('DEV','VAL','OOS')}),
        controls=dict(total=len(controls), measured=len(ct_r)),
        mre_by_sample={s:stats([r for r in ev_r if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        mre_oos_horizons={f'net{h}':stats(oos,f'net{h}') for h in CFG['horizons_minutes']},
        mre_oos_gross120=stats(oos,'gross120'), mre_oos_mfe120=stats(oos,'mfe120'), mre_oos_mae120=stats(oos,'mae120'),
        control_by_sample={s:stats([r for r in ct_r if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        mre_by_year={y:stats([r for r in ev_r if r['detect_ts'][:4]==str(y)]) for y in (2021,2022,2023,2024,2025,2026)},
        mre_by_session={s:stats([r for r in ev_r if r['session']==s]) for s in ('asie','europe','chevauchement','amerique','nuit')},
        mre_oos_mechanism=dict(
            returned_to_ref_share=round(sum(1 for r in oos if r['returned_to_ref120'])/max(1,sum(1 for r in oos if r['returned_to_ref120'] is not None)),3),
            invalidated_share=round(sum(1 for r in oos if r['invalidated120'])/max(1,sum(1 for r in oos if r['invalidated120'] is not None)),3),
            median_minutes_to_ref=(st.median([r['minutes_to_ref'] for r in oos if r['minutes_to_ref'] is not None]) if any(r['minutes_to_ref'] is not None for r in oos) else None)),
        mre_slippage_oos={str(s):round(st.median([r['net120']-s for r in oos if r['net120'] is not None]),3) for s in CFG['slippage_scenarios_bp_hypothetical']},
        mre_ic_overlap=dict(share_oos=round(sum(1 for r in oos if r['ic_overlap'])/max(1,len(oos)),3),
                            without_ic_oos=stats([r for r in oos if not r['ic_overlap']]),
                            with_ic_oos=stats([r for r in oos if r['ic_overlap']])),
        mre_vex={k:stats([r for r in ev_r if r['vex_expansion']==(k=='with_expansion')]) for k in ('with_expansion','without_expansion')},
        mre_degraded={k:stats([r for r in ev_r if (r['spread_det']>CFG['degraded_spread_bp'])==(k=='degraded')]) for k in ('degraded','normal')},
        mre_low_frozen_oos=stats([r for r in oos if r['frozen_share']<0.5]),
        events_csv_sha256={})
    for name in ('mre001_events.csv','mre001_controls.csv'):
        summary['events_csv_sha256'][name]=hashlib.sha256((OUT/name).read_bytes()).hexdigest()
    (OUT/'mre001_summary.json').write_text(json.dumps(summary,indent=1,default=str))
    print(json.dumps(summary,indent=1,default=str)[:3000])

if __name__=='__main__': main()
