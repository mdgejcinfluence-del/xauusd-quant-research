"""IC-002 event study. Executes EXACTLY IC002_PREREGISTRATION.md (hash-registered
seq 795-796 before any computation). Pure stdlib, deterministic, no tuning."""
import gzip, csv, json, pathlib, sys, hashlib, random, math, statistics as st
from datetime import datetime
sys.path.insert(0, 'research/volatility_expansion_engine/VEX006')
from vex.engine import VexEngine

CFG = json.loads(pathlib.Path('research/impulse_continuation_engine/IC002/config/ic002_config.json').read_text())
ROOT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
OUT = pathlib.Path('research/impulse_continuation_engine/IC002/results'); OUT.mkdir(parents=True, exist_ok=True)
W = CFG['window_bars']; VP = CFG['vol_prior_bars']; HBARS = [h//5 for h in CFG['horizons_minutes']]

def load_m5():
    bars = []
    for f in sorted(ROOT.glob('BARS_XAUUSD_*.csv.gz')):
        groups = {}
        with gzip.open(f,'rt') as fh:
            for row in csv.DictReader(fh):
                ts = datetime.fromisoformat(row['ts']); key = ts.replace(minute=ts.minute//5*5, second=0)
                groups.setdefault(key, []).append(row)
        for ts in sorted(groups):
            rows = groups[ts]
            if len(rows) < 3: continue
            def ohlc(p):
                v = [(float(r[p+'_o']),float(r[p+'_h']),float(r[p+'_l']),float(r[p+'_c'])) for r in rows]
                return v[0][0], max(x[1] for x in v), min(x[2] for x in v), v[-1][3]
            bo,bh,bl,bc = ohlc('bid'); ao,ah,al,ac = ohlc('ask')
            bars.append(dict(ts=ts,bo=bo,bh=bh,bl=bl,bc=bc,ao=ao,ah=ah,al=al,ac=ac,
                             mid_c=(bc+ac)/2, spread_bp=(ac-bc)/bc*1e4, file=f.name))
    bars.sort(key=lambda b: b['ts']); seg = 0
    for i,b in enumerate(bars):
        if i and (b['ts']-bars[i-1]['ts']).total_seconds() > CFG['max_gap_minutes']*60: seg += 1
        b['seg']=seg; b['idx']=i
        b['lr'] = math.log(b['mid_c']/bars[i-1]['mid_c']) if i and bars[i-1]['mid_c']>0 and b['seg']==bars[i-1]['seg'] else None
    return bars

def session_of(ts):
    h=ts.hour
    for name,(a,b) in {'asie':(0,7),'europe':(7,12),'chevauchement':(12,17),'amerique':(17,21),'nuit':(21,24)}.items():
        if a<=h<b: return name
    return 'nuit'
def sample_of(ts):
    d=ts.strftime('%Y-%m')
    return 'DEV' if d<='2023-12' else ('VAL' if d<='2024-04' else 'OOS')

def compute_scores(bars):
    """For each bar t: score/ER/sigma_W using ONLY bars <= t (sigma strictly before window)."""
    out = {}
    for t in range(len(bars)):
        if t < W+VP: continue
        seg = bars[t]['seg']
        win = bars[t-W+1:t+1]; prior = bars[t-W-VP+1:t-W+1]
        if any(b['seg']!=seg for b in win+prior): continue
        rets = [b['lr'] for b in win]; prets = [b['lr'] for b in prior]
        if any(r is None for r in rets+prets): continue
        gross = sum(abs(r) for r in rets)
        if gross == 0: continue
        D = sum(rets)*1e4
        sigma = math.sqrt(sum(r*r for r in prets))*1e4
        if sigma <= 0: continue
        sigma_w = sigma*math.sqrt(W/VP)
        out[t] = dict(score=D/sigma_w, ER=abs(D/1e4)/gross, D_bp=D, sigma_w_bp=sigma_w,
                      same_sign_share=sum(1 for r in rets if (r>0)==(D>0))/W,
                      origin_close=bars[t-W]['mid_c'])
    return out

def detect(bars, scores):
    events=[]; last=-10**9
    for t in sorted(scores):
        s=scores[t]
        if t-last <= CFG['refractory_bars']: continue
        if abs(s['score'])>=CFG['score_threshold'] and s['ER']>=CFG['efficiency_threshold']:
            events.append(dict(detect_idx=t, detect_ts=bars[t]['ts'], direction='up' if s['D_bp']>0 else 'down', **s))
            last=t
    return events

def measure(bars, ev, kind):
    j=ev['detect_idx']; long_ = ev['direction']=='up'
    if j+1>=len(bars) or bars[j+1]['seg']!=bars[j]['seg']: return None
    e=bars[j+1]; entry_exec = e['ao'] if long_ else e['bo']; entry_mid=(e['bo']+e['ao'])/2
    if entry_exec<=0: return None
    r=dict(kind=kind, detect_ts=ev['detect_ts'].isoformat(), direction=ev['direction'],
           score=round(ev['score'],3), ER=round(ev['ER'],3), D_bp=round(ev['D_bp'],3),
           sigma_w_bp=round(ev['sigma_w_bp'],3), same_sign_share=ev['same_sign_share'],
           session=session_of(ev['detect_ts']), sample=sample_of(ev['detect_ts']),
           spread_det=bars[j]['spread_bp'], entry_ts=e['ts'].isoformat(),
           mature_descriptive=abs(ev['score'])>=CFG['maturity_score_descriptive'])
    origin=ev['origin_close']
    path24=[x for x in bars[j+1:j+25] if x['seg']==bars[j]['seg']]
    r['invalidated24']=any((x['mid_c']<origin) if long_ else (x['mid_c']>origin) for x in path24) if path24 else None
    for h,hb in zip(CFG['horizons_minutes'], HBARS):
        if j+hb>=len(bars) or bars[j+hb]['seg']!=bars[j]['seg']:
            r[f'net{h}']=None; continue
        path=bars[j+1:j+hb+1]; last=path[-1]
        if long_:
            net=(last['bc']-entry_exec)/entry_exec*1e4; gross=(last['mid_c']-entry_mid)/entry_mid*1e4
            mfe=(max(x['bh'] for x in path)-entry_exec)/entry_exec*1e4; mae=(min(x['al'] for x in path)-entry_exec)/entry_exec*1e4
            tt=max(path,key=lambda x:x['bh'])['ts']
        else:
            net=(entry_exec-last['ac'])/entry_exec*1e4; gross=(entry_mid-last['mid_c'])/entry_mid*1e4
            mfe=(entry_exec-min(x['bl'] for x in path))/entry_exec*1e4; mae=(entry_exec-max(x['ah'] for x in path))/entry_exec*1e4
            tt=min(path,key=lambda x:x['bl'])['ts']
        r[f'net{h}']=round(net,3); r[f'gross{h}']=round(gross,3); r[f'mfe{h}']=round(mfe,3); r[f'mae{h}']=round(mae,3)
        r[f'tt_mfe{h}']=int((tt-e['ts']).total_seconds()//60)+5
    if r.get('gross120') is not None:
        r['consolidation120'] = (not r['invalidated24']) and abs(r['gross120'])<=r['sigma_w_bp']
    return r

def q(vals,p):
    v=sorted(vals); return v[min(len(v)-1,max(0,int(p*len(v))))] if v else None

def cluster_ci(rows, key='net120'):
    by={}
    for r in rows:
        if r.get(key) is not None: by.setdefault(r['detect_ts'][:10],[]).append(r[key])
    days=sorted(by)
    if len(days)<10: return [None,None]
    rng=random.Random(CFG['bootstrap']['seed']); meds=[]
    for _ in range(CFG['bootstrap']['draws']):
        vals=[]
        for _ in range(len(days)): vals += by[days[rng.randrange(len(days))]]
        meds.append(st.median(vals))
    meds.sort(); return [round(meds[int(.025*len(meds))],3), round(meds[int(.975*len(meds))],3)]

def stats(rows,key='net120'):
    v=[r[key] for r in rows if r.get(key) is not None]
    if not v: return dict(n=0)
    return dict(n=len(v), median=round(st.median(v),3), ci95_cluster=cluster_ci(rows,key),
                q10=round(q(v,.1),3), q25=round(q(v,.25),3), q75=round(q(v,.75),3), q90=round(q(v,.9),3),
                share_pos=round(sum(1 for x in v if x>0)/len(v),3))

def main():
    bars=load_m5(); scores=compute_scores(bars); events=detect(bars,scores)
    ev_idx={e['detect_idx'] for e in events}
    # controls: ordinary movements, matched by sample+session, nearest sigma_w, no reuse, >=24 bars from impulses
    import bisect
    pools={}
    for t,s in scores.items():
        if CFG['control_score_range'][0] <= abs(s['score']) < CFG['control_score_range'][1] and s['ER']>=CFG['efficiency_threshold']:
            if any(abs(t-i)<=24 for i in ()): pass
            pools.setdefault((sample_of(bars[t]['ts']), session_of(bars[t]['ts'])), []).append((s['sigma_w_bp'], t, s))
    for k in pools: pools[k].sort()
    used=set(); controls=[]
    impulse_sorted=sorted(ev_idx)
    for ev in events:
        key=(sample_of(ev['detect_ts']), session_of(ev['detect_ts'])); pool=pools.get(key,[])
        sig=[p[0] for p in pool]; pos=bisect.bisect_left(sig, ev['sigma_w_bp'])
        found=None
        for step in range(0, 400):
            for cand_pos in (pos+step, pos-step):
                if 0<=cand_pos<len(pool):
                    _,t,s = pool[cand_pos]
                    if t in used: continue
                    k2=bisect.bisect_left(impulse_sorted, t)
                    near = (k2<len(impulse_sorted) and abs(impulse_sorted[k2]-t)<=24) or (k2>0 and abs(impulse_sorted[k2-1]-t)<=24)
                    if near: continue
                    found=(t,s); break
            if found: break
        if found:
            t,s=found; used.add(t)
            controls.append(dict(detect_idx=t, detect_ts=bars[t]['ts'], direction='up' if s['D_bp']>0 else 'down', **s))
    ev_r=[m for m in (measure(bars,e,'impulse') for e in events) if m]
    ct_r=[m for m in (measure(bars,e,'control') for e in controls) if m]
    for rows,name in ((ev_r,'ic002_events_impulses.csv'),(ct_r,'ic002_events_controls.csv')):
        keys=sorted({k for r in rows for k in r})
        with open(OUT/name,'w',newline='') as fh:
            w=csv.DictWriter(fh,fieldnames=keys); w.writeheader()
            for r in rows: w.writerow({k:r.get(k) for k in keys})
    # VEX labels
    vex_state={}; eng=VexEngine(); by_file={}
    for b in bars: by_file.setdefault(b['file'],[]).append(b)
    for fname,fb in by_file.items():
        rows=[dict(ts=b['ts'],bid_c=b['bc'],ask_c=b['ac'],bid_o=b['bo'],bid_h=b['bh'],bid_l=b['bl'],ask_o=b['ao'],ask_h=b['ah'],ask_l=b['al']) for b in fb]
        res=eng.run(rows)
        for b,s in zip(fb,res['states']): vex_state[b['ts']]=s
    EXP={'TRANSITION','EXPANSION','EXPANSION_MATURE'}
    for r in ev_r: r['vex_at_det']=vex_state.get(datetime.fromisoformat(r['detect_ts']))
    for r in ev_r: r['vex_expansion']=r['vex_at_det'] in EXP
    exp_onsets=0; prev=None
    for b in bars:
        s=vex_state.get(b['ts'])
        if s=='EXPANSION' and prev!='EXPANSION':
            if not any(abs(b['idx']-e['detect_idx'])<=12 for e in events): exp_onsets+=1
        prev=s
    oos=[r for r in ev_r if r['sample']=='OOS']; oos_c=[r for r in ct_r if r['sample']=='OOS']
    summary=dict(bars_m5=len(bars), eligible_scored=len(scores),
        impulses=dict(total=len(events), measured=len(ev_r),
                      by_sample={s: sum(1 for r in ev_r if r['sample']==s) for s in ('DEV','VAL','OOS')}),
        controls=dict(total=len(controls), measured=len(ct_r)),
        impulse_by_sample={s: stats([r for r in ev_r if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        impulse_oos_horizons={f'net{h}': stats(oos,f'net{h}') for h in CFG['horizons_minutes']},
        impulse_oos_gross120=stats(oos,'gross120'), impulse_oos_mfe120=stats(oos,'mfe120'), impulse_oos_mae120=stats(oos,'mae120'),
        control_by_sample={s: stats([r for r in ct_r if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        impulse_by_year={y: stats([r for r in ev_r if r['detect_ts'][:4]==str(y)]) for y in (2021,2022,2023,2024,2025,2026)},
        impulse_by_session={s: stats([r for r in ev_r if r['session']==s]) for s in ('asie','europe','chevauchement','amerique','nuit')},
        impulse_oos_outcomes=dict(
            continuation_share120=round(sum(1 for r in oos if (r.get('net120') or -1)>0)/max(1,len([r for r in oos if r.get('net120') is not None])),3),
            invalidated24_share=round(sum(1 for r in oos if r['invalidated24'])/max(1,sum(1 for r in oos if r['invalidated24'] is not None)),3),
            consolidation_share=round(sum(1 for r in oos if r.get('consolidation120'))/max(1,sum(1 for r in oos if r.get('consolidation120') is not None)),3)),
        impulse_slippage_oos={str(s): round(st.median([r['net120']-s for r in oos if r['net120'] is not None]),3) for s in CFG['slippage_scenarios_bp_hypothetical']},
        impulse_degraded={k: stats([r for r in ev_r if (r['spread_det']>CFG['degraded_spread_bp'])==(k=='degraded')]) for k in ('degraded','normal')},
        impulse_vex={k: stats([r for r in ev_r if r['vex_expansion']==(k=='with_expansion')]) for k in ('with_expansion','without_expansion')},
        impulse_mature_descriptive=stats([r for r in ev_r if r['mature_descriptive']]),
        vex_expansion_onsets_without_ic=exp_onsets,
        fa002_historical_control_declared="FA-002 accepted breakouts fade net120 OOS median -4.22 bp (same data, NOT independent)",
        events_csv_sha256={})
    for name in ('ic002_events_impulses.csv','ic002_events_controls.csv'):
        summary['events_csv_sha256'][name]=hashlib.sha256((OUT/name).read_bytes()).hexdigest()
    (OUT/'ic002_summary.json').write_text(json.dumps(summary,indent=1,default=str))
    print(json.dumps(summary,indent=1,default=str)[:3500])

if __name__=='__main__': main()
