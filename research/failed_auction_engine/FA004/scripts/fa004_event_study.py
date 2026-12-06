"""FA-004 event study. Executes EXACTLY FA004_PREREGISTRATION.md (registered
seq 803-804 before computation). Pure stdlib + VEX engine labels. Deterministic."""
import gzip, csv, json, pathlib, sys, hashlib, random, statistics as st
from datetime import datetime, timedelta
sys.path.insert(0, 'research/volatility_expansion_engine/VEX006')
from vex.engine import VexEngine

CFG = json.loads(pathlib.Path('research/failed_auction_engine/FA004/config/fa004_config.json').read_text())
ROOT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
OUT = pathlib.Path('research/failed_auction_engine/FA004/results'); OUT.mkdir(parents=True, exist_ok=True)
HBARS=[h//5 for h in CFG['horizons_minutes']]; W=CFG['window_bars']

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
    return bars

def session_of(ts):
    h=ts.hour
    for name,(a,b) in {'asie':(0,7),'europe':(7,12),'chevauchement':(12,17),'amerique':(17,21),'nuit':(21,24)}.items():
        if a<=h<b: return name
    return 'nuit'
def sample_of(ts):
    d=ts.strftime('%Y-%m'); return 'DEV' if d<='2023-12' else ('VAL' if d<='2024-04' else 'OOS')

def classify_day(day_bars, Lh, Ll):
    """Returns events with group in {A,B,C,U}. Causal, day-scoped."""
    out=[]
    for direction in ('up','down'):
        L = Lh if direction=='up' else Ll
        if L is None: continue
        refr=-1; cand=None
        for k,b in enumerate(day_bars):
            crossed=(b['bh']>L) if direction=='up' else (b['bl']<L)
            beyond=(b['bc']>L) if direction=='up' else (b['bc']<L)
            inside=(b['bc']<=L) if direction=='up' else (b['bc']>=L)
            if cand is None:
                if k<=refr: continue
                if crossed:
                    cand=dict(start=k, extreme=b['bh'] if direction=='up' else b['bl'],
                              closes_beyond=1 if beyond else 0, reint=None)
            else:
                cand['extreme']=max(cand['extreme'],b['bh']) if direction=='up' else min(cand['extreme'],b['bl'])
                if beyond: cand['closes_beyond']+=1
                if inside and cand['reint'] is None:
                    cand['reint']=k
                    grp='B' if cand['closes_beyond']<=CFG['no_accept_max_closes_beyond'] else 'A'
                    out.append(dict(group=grp,direction=direction,level=L,extreme=cand['extreme'],
                        sweep_idx=day_bars[cand['start']]['idx'],confirm_idx=b['idx'],
                        sweep_ts=day_bars[cand['start']]['ts'],confirm_ts=b['ts'],
                        closes_beyond=cand['closes_beyond'],spread_conf=b['spread_bp']))
                    refr=k+CFG['refractory_bars_after_resolution']; cand=None
                elif k-cand['start']>=W-1:
                    grp='C' if cand['closes_beyond']>=CFG['accept_min_closes_beyond'] else 'U'
                    out.append(dict(group=grp,direction=direction,level=L,extreme=cand['extreme'],
                        sweep_idx=day_bars[cand['start']]['idx'],confirm_idx=b['idx'],
                        sweep_ts=day_bars[cand['start']]['ts'],confirm_ts=b['ts'],
                        closes_beyond=cand['closes_beyond'],spread_conf=b['spread_bp']))
                    refr=k+CFG['refractory_bars_after_resolution']; cand=None
    return out

def measure(bars, ev):
    j=ev['confirm_idx']; short=(ev['direction']=='up')
    if j+1>=len(bars) or bars[j+1]['seg']!=bars[j]['seg']: return None
    e=bars[j+1]; entry_exec=e['bo'] if short else e['ao']; entry_mid=(e['bo']+e['ao'])/2
    if entry_exec<=0: return None
    r=dict(ev); r.update(session=session_of(ev['confirm_ts']), sample=sample_of(ev['confirm_ts']),
        excursion_bp=round(abs(ev['extreme']-ev['level'])/ev['level']*1e4,3), entry_ts=e['ts'].isoformat())
    path24=[x for x in bars[j+1:j+25] if x['seg']==bars[j]['seg']]
    r['invalidated24']=any((x['bc']>ev['extreme']) if short else (x['bc']<ev['extreme']) for x in path24) if path24 else None
    for h,hb in zip(CFG['horizons_minutes'],HBARS):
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

def _cluster_groups(rows,key):
    by={}
    for r in rows:
        if r.get(key) is not None: by.setdefault(str(r['confirm_ts'])[:10],[]).append(r[key])
    return by
def cluster_ci(rows,key='net120'):
    by=_cluster_groups(rows,key); days=sorted(by)
    if len(days)<10: return [None,None]
    rng=random.Random(CFG['bootstrap']['seed']); meds=[]
    for _ in range(CFG['bootstrap']['draws']):
        vals=[]
        for _ in range(len(days)): vals+=by[days[rng.randrange(len(days))]]
        meds.append(st.median(vals))
    meds.sort(); return [round(meds[int(.025*len(meds))],3),round(meds[int(.975*len(meds))],3)]
def cluster_diff_ci(rows1,rows2,key='net120',mode='median'):
    b1,b2=_cluster_groups(rows1,key),_cluster_groups(rows2,key)
    d1,d2=sorted(b1),sorted(b2)
    if len(d1)<10 or len(d2)<10: return [None,None]
    rng=random.Random(CFG['bootstrap']['seed']); diffs=[]
    for _ in range(CFG['bootstrap']['draws']):
        v1=[];v2=[]
        for _ in range(len(d1)): v1+=b1[d1[rng.randrange(len(d1))]]
        for _ in range(len(d2)): v2+=b2[d2[rng.randrange(len(d2))]]
        f=(lambda v: st.median(v)) if mode=='median' else (lambda v: sum(v)/len(v))
        diffs.append(f(v1)-f(v2))
    diffs.sort(); return [round(diffs[int(.025*len(diffs))],3),round(diffs[int(.975*len(diffs))],3)]
def stats(rows,key='net120'):
    v=[r[key] for r in rows if r.get(key) is not None]
    if not v: return dict(n=0)
    return dict(n=len(v),median=round(st.median(v),3),ci95_cluster=cluster_ci(rows,key),
        q10=round(q(v,.1),3),q25=round(q(v,.25),3),q75=round(q(v,.75),3),q90=round(q(v,.9),3),
        share_pos=round(sum(1 for x in v if x>0)/len(v),3))

def main():
    bars=load_m5(); by_day={}
    for b in bars: by_day.setdefault(b['ts'].date(),[]).append(b)
    days=sorted(by_day); levels={}
    for i,d in enumerate(days):
        if i==0: continue
        prev=by_day[days[i-1]]
        if len(prev)>=CFG['min_prior_day_m5_bars']:
            levels[d]=(max(x['bh'] for x in prev), min(x['bl'] for x in prev))
    events=[]
    for d in days:
        if d in levels: events+=classify_day(by_day[d],*levels[d])
    measured=[m for m in (measure(bars,e) for e in events) if m]
    # revisit (secondary): zone [level, extreme], next present days offsets 1..6
    day_index={d:i for i,d in enumerate(days)}
    for r in measured:
        d0=r['confirm_ts'].date(); i0=day_index[d0]
        lo,hi=min(r['level'],r['extreme']),max(r['level'],r['extreme'])
        r['revisit_day']=None; r['revisit_observable']=i0+6 < len(days)
        if r['revisit_observable']:
            for off in range(1,7):
                db=by_day[days[i0+off]]
                if any(b['bh']>=lo and b['bl']<=hi for b in db):
                    r['revisit_day']=off; break
        r['revisited_6d']=(r['revisit_day'] is not None)
    # VEX labels
    vex_state={}; eng=VexEngine(); by_file={}
    for b in bars: by_file.setdefault(b['file'],[]).append(b)
    for fname,fb in by_file.items():
        rows=[dict(ts=b['ts'],bid_c=b['bc'],ask_c=b['ac'],bid_o=b['bo'],bid_h=b['bh'],bid_l=b['bl'],ask_o=b['ao'],ask_h=b['ah'],ask_l=b['al']) for b in fb]
        res=eng.run(rows)
        for b,s in zip(fb,res['states']): vex_state[b['ts']]=s
    for r in measured: r['vex_state']=vex_state.get(r['confirm_ts'])
    keys=sorted({k for r in measured for k in r})
    with open(OUT/'fa004_events.csv','w',newline='') as fh:
        wtr=csv.DictWriter(fh,fieldnames=keys); wtr.writeheader()
        for r in measured: wtr.writerow({k:r.get(k) for k in keys})
    G={g:[r for r in measured if r['group']==g] for g in 'ABCU'}
    oos={g:[r for r in G[g] if r['sample']=='OOS'] for g in 'ABC'}
    B6=[r for r in G['B'] if r['revisit_observable']]; C6=[r for r in G['C'] if r['revisit_observable']]
    rate=lambda rows: round(sum(1 for r in rows if r['revisited_6d'])/len(rows),3) if rows else None
    summary=dict(bars_m5=len(bars),days=len(days),
        groups={g:dict(total=len(G[g]),by_sample={s:sum(1 for r in G[g] if r['sample']==s) for s in ('DEV','VAL','OOS')}) for g in 'ABCU'},
        group_by_sample_net120={g:{s:stats([r for r in G[g] if r['sample']==s]) for s in ('DEV','VAL','OOS')} for g in 'ABC'},
        A_all_FA002_perimeter={s:stats([r for r in measured if r['group'] in ('A','B') and r['sample']==s]) for s in ('DEV','VAL','OOS')},
        B_minus_Aall_median_net120_oos=dict(
            diff_bp=round(st.median([r['net120'] for r in oos['B'] if r['net120'] is not None])-st.median([r['net120'] for r in measured if r['group'] in ('A','B') and r['sample']=='OOS' and r['net120'] is not None]),3),
            ci95_cluster=cluster_diff_ci(oos['B'],[r for r in measured if r['group'] in ('A','B') and r['sample']=='OOS'])),
        revisit_diff_ci95_cluster=cluster_diff_ci([r for r in G['B'] if r['revisit_observable']],[r for r in G['C'] if r['revisit_observable']],'revisited_6d',mode='mean'),
        B_oos_horizons={f'net{h}':stats(oos['B'],f'net{h}') for h in CFG['horizons_minutes']},
        B_minus_A_median_net120_oos=dict(
            diff_bp=round(st.median([r['net120'] for r in oos['B'] if r['net120'] is not None])-st.median([r['net120'] for r in oos['A'] if r['net120'] is not None]),3),
            ci95_cluster=cluster_diff_ci(oos['B'],oos['A'])),
        B_minus_C_median_net120_oos=round(st.median([r['net120'] for r in oos['B'] if r['net120'] is not None])-st.median([r['net120'] for r in oos['C'] if r['net120'] is not None]),3) if oos['C'] else None,
        B_slippage_oos={str(s):round(st.median([r['net120']-s for r in oos['B'] if r['net120'] is not None]),3) for s in CFG['slippage_scenarios_bp_hypothetical']},
        B_by_year={y:stats([r for r in G['B'] if str(r['confirm_ts'])[:4]==str(y)]) for y in (2021,2022,2023,2024,2025,2026)},
        B_by_session={s:stats([r for r in G['B'] if r['session']==s]) for s in ('asie','europe','chevauchement','amerique','nuit')},
        B_by_vex={s:stats([r for r in G['B'] if r['vex_state']==s]) for s in ('NORMAL','CONTRACTION','TRANSITION','EXPANSION','EXPANSION_MATURE','DECAY','UNKNOWN')},
        B_invalidated24_share=round(sum(1 for r in G['B'] if r['invalidated24'])/max(1,sum(1 for r in G['B'] if r['invalidated24'] is not None)),3),
        A_invalidated24_share=round(sum(1 for r in G['A'] if r['invalidated24'])/max(1,sum(1 for r in G['A'] if r['invalidated24'] is not None)),3),
        revisit=dict(B_n_observable=len(B6),C_n_observable=len(C6),
            B_rate6=rate(B6),C_rate6=rate(C6),
            diff_points=round(100*((rate(B6) or 0)-(rate(C6) or 0)),1) if B6 and C6 else None,
            B_rate_by_offset={o:round(sum(1 for r in B6 if r['revisit_day'] is not None and r['revisit_day']<=o)/len(B6),3) if B6 else None for o in CFG['revisit_day_offsets']},
            B_median_first_day=(st.median([r['revisit_day'] for r in B6 if r['revisit_day'] is not None]) if any(r['revisit_day'] for r in B6) else None),
            excluded_not_observable=len([r for r in measured if not r['revisit_observable']])),
        events_csv_sha256=hashlib.sha256((OUT/'fa004_events.csv').read_bytes()).hexdigest())
    (OUT/'fa004_summary.json').write_text(json.dumps(summary,indent=1,default=str))
    print(json.dumps(summary,indent=1,default=str)[:3500])

if __name__=='__main__': main()
