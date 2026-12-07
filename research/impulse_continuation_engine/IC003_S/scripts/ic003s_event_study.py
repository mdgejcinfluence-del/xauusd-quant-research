#!/usr/bin/env python3
"""IC-003-S etude de sequence preenregistree (analyse, pas un systeme de trading).
Protocole gele: IC003_S_PREREGISTRATION.md (test 136 consomme avant calcul). Stdlib + VEX-006 en lecture seule."""
import gzip, csv, json, pathlib, sys, hashlib, random, math, statistics as st
from datetime import datetime, timedelta
sys.path.insert(0, 'research/volatility_expansion_engine/VEX006')
from vex.engine import VexEngine
ROOT=pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
OUT=pathlib.Path('research/impulse_continuation_engine/IC003_S/results'); OUT.mkdir(parents=True, exist_ok=True)
W,VP=6,12
def load_m5_and_m1():
    bars=[]; frozen={}
    for f in sorted(ROOT.glob('BARS_XAUUSD_*.csv.gz')):
        groups={}
        with gzip.open(f,'rt') as fh:
            for row in csv.DictReader(fh):
                ts=datetime.fromisoformat(row['ts']); key=ts.replace(minute=ts.minute//5*5,second=0)
                groups.setdefault(key,[]).append(row)
                frozen[ts]=(float(row['bid_o'])==float(row['bid_h'])==float(row['bid_l'])==float(row['bid_c']))
        for ts in sorted(groups):
            rows=groups[ts]
            if len(rows)<3: continue
            def ohlc(p):
                v=[(float(r[p+'_o']),float(r[p+'_h']),float(r[p+'_l']),float(r[p+'_c'])) for r in rows]
                return v[0][0],max(x[1] for x in v),min(x[2] for x in v),v[-1][3]
            bo,bh,bl,bc=ohlc('bid'); ao,ah,al,ac=ohlc('ask')
            bars.append(dict(ts=ts,bo=bo,bh=bh,bl=bl,bc=bc,ao=ao,ah=ah,al=al,ac=ac,mid_c=(bc+ac)/2,spread_bp=(ac-bc)/bc*1e4,file=f.name))
    bars.sort(key=lambda b:b['ts']); seg=0
    for i,b in enumerate(bars):
        if i and (b['ts']-bars[i-1]['ts']).total_seconds()>600: seg+=1
        b['seg']=seg; b['idx']=i
        b['lr']=math.log(b['mid_c']/bars[i-1]['mid_c']) if i and bars[i-1]['mid_c']>0 and b['seg']==bars[i-1]['seg'] else None
    return bars,frozen
def session_of(ts):
    h=ts.hour
    for name,(a,b) in {'asie':(0,7),'europe':(7,12),'chevauchement':(12,17),'amerique':(17,21),'nuit':(21,24)}.items():
        if a<=h<b: return name
    return 'nuit'
def sample_of(ts):
    d=ts.strftime('%Y-%m'); return 'DEV' if d<='2023-12' else ('VAL' if d<='2024-04' else 'OOS')
bars,frozen=load_m5_and_m1()
print('bars',len(bars))
# scores (identique IC-002)
scores={}
for t in range(len(bars)):
    if t<W+VP: continue
    seg=bars[t]['seg']; win=bars[t-W+1:t+1]; prior=bars[t-W-VP+1:t-W+1]
    if any(b['seg']!=seg for b in win+prior): continue
    rets=[b['lr'] for b in win]; prets=[b['lr'] for b in prior]
    if any(r is None for r in rets+prets): continue
    gross=sum(abs(r) for r in rets)
    if gross==0: continue
    D=sum(rets)*1e4; sigma=math.sqrt(sum(r*r for r in prets))*1e4
    if sigma<=0: continue
    scores[t]=dict(score=D/(sigma*math.sqrt(W/VP)),ER=abs(D/1e4)/gross,D_bp=D,sigma_w_bp=sigma*math.sqrt(W/VP),origin_close=bars[t-W]['mid_c'])
def ffrac(t0,t1):
    n=int((t1-t0).total_seconds()/60); vals=[frozen[t0+timedelta(minutes=i)] for i in range(n) if t0+timedelta(minutes=i) in frozen]
    return sum(vals)/len(vals) if vals else 1.0
def run_before(t):
    n=0; tt=t-timedelta(minutes=1)
    while frozen.get(tt): n+=1; tt-=timedelta(minutes=1)
    return n
def anti_restart(t):
    win_start=bars[t-W+1]['ts']; det_end=bars[t]['ts']+timedelta(minutes=5)
    if run_before(win_start)>=10: return 'R1_FROZEN_RUN'
    if ffrac(win_start-timedelta(minutes=60),win_start)>0.20: return 'R2_REF_FROZEN'
    if ffrac(win_start,det_end)>0.20: return 'R3_WINDOW_FROZEN'
    return None
def detect(kind):
    evs=[]; last=-10**9
    for t in sorted(scores):
        s=scores[t]
        ok = (abs(s['score'])>=2.0 and s['ER']>=0.5) if kind=='impulse' else (0.5<=abs(s['score'])<1.5 and s['ER']>=0.5)
        if ok and t-last>12:
            evs.append((t,s)); 
            if kind=='impulse': last=t
    return evs
imp_candidates=detect('impulse')
print('impulse candidates (pre-filtre)',len(imp_candidates))
def sequence(t,s):
    """Retourne dict classe + mesures. Entree de mesure: barre suivant la confirmation (reprise) ou suivant la detection (benchmark)."""
    long_=s['D_bp']>0; P0=s['origin_close']; P1=bars[t]['mid_c']; rng_imp=(P1-P0) if long_ else (P0-P1)
    if rng_imp<=0: return None
    seg=bars[t]['seg']; maxdepth=0.0; conf=None; outcome=None
    for k in range(1,25):
        if t+k>=len(bars) or bars[t+k]['seg']!=seg: return {'class':'DATA_INSUFFICIENT'}
        c=bars[t+k]['mid_c']
        depth=((P1-c)/rng_imp) if long_ else ((c-P1)/rng_imp)
        maxdepth=max(maxdepth,depth)
        if depth>=1.0: outcome='REVERSAL_INVALIDATED'; break
        if depth>0.5: outcome='CORRECTION_TOO_DEEP'; break
        if (c>P1) if long_ else (c<P1): conf=t+k; outcome='RESUMPTION_CONFIRMED'; break
    if outcome is None: outcome='NO_RESUMPTION'
    r={'class':outcome,'max_depth':round(maxdepth,3),'delay_bars':(conf-t) if conf else None}
    def measure_from(j):
        if j+1>=len(bars) or bars[j+1]['seg']!=seg: return None
        e=bars[j+1]; entry=e['ao'] if long_ else e['bo']; emid=(e['bo']+e['ao'])/2
        out={}
        for H,hb in ((30,6),(60,12),(120,24)):
            if j+hb>=len(bars) or bars[j+hb]['seg']!=seg: out[f'net{H}']=None; continue
            path=bars[j+1:j+hb+1]; last=path[-1]
            if long_:
                out[f'net{H}']=round((last['bc']-entry)/entry*1e4,3); out[f'gross{H}']=round((last['mid_c']-emid)/emid*1e4,3)
                out[f'mfe{H}']=round((max(x['bh'] for x in path)-entry)/entry*1e4,3); out[f'mae{H}']=round((min(x['al'] for x in path)-entry)/entry*1e4,3)
            else:
                out[f'net{H}']=round((entry-last['ac'])/entry*1e4,3); out[f'gross{H}']=round((emid-last['mid_c'])/emid*1e4,3)
                out[f'mfe{H}']=round((entry-min(x['bl'] for x in path))/entry*1e4,3); out[f'mae{H}']=round((entry-max(x['ah'] for x in path))/entry*1e4,3)
        return out
    if conf: r.update(measure_from(conf) or {})
    r['follow_net120']=(measure_from(t) or {}).get('net120')
    return r
def process(cands, kind):
    rows=[]; filt={'R1_FROZEN_RUN':0,'R2_REF_FROZEN':0,'R3_WINDOW_FROZEN':0}
    for t,s in cands:
        fr=anti_restart(t)
        if fr: filt[fr]+=1; continue
        sq=sequence(t,s)
        if sq is None: continue
        r={'kind':kind,'detect_ts':bars[t]['ts'].isoformat(),'direction':'up' if s['D_bp']>0 else 'down','score':round(s['score'],3),'ER':round(s['ER'],3),'D_bp':round(s['D_bp'],2),'sigma_w_bp':round(s['sigma_w_bp'],2),'session':session_of(bars[t]['ts']),'sample':sample_of(bars[t]['ts']),'spread_det':round(bars[t]['spread_bp'],2),'detect_idx':t}
        r.update(sq); rows.append(r)
    return rows,filt
imp_rows,imp_filt=process(imp_candidates,'impulse')
print('impulses admissibles',len(imp_rows),'filtrees',imp_filt)
# controles apparies echantillon+session, plus proche sigma, sans remise, loin des impulsions (repris d'IC-002)
import bisect
pools={}
for t,s in scores.items():
    if 0.5<=abs(s['score'])<1.5 and s['ER']>=0.5: pools.setdefault((sample_of(bars[t]['ts']),session_of(bars[t]['ts'])),[]).append((s['sigma_w_bp'],t,s))
for k in pools: pools[k].sort()
imp_idx=sorted(t for t,_ in imp_candidates); used=set(); ct_cands=[]
for t,s in imp_candidates:
    key=(sample_of(bars[t]['ts']),session_of(bars[t]['ts'])); pool=pools.get(key,[])
    sig=[p[0] for p in pool]; pos=bisect.bisect_left(sig,s['sigma_w_bp']); found=None
    for step in range(400):
        for cp in (pos+step,pos-step):
            if 0<=cp<len(pool):
                _,tt,ss=pool[cp]
                if tt in used: continue
                k2=bisect.bisect_left(imp_idx,tt)
                if (k2<len(imp_idx) and abs(imp_idx[k2]-tt)<=24) or (k2>0 and abs(imp_idx[k2-1]-tt)<=24): continue
                found=(tt,ss); break
        if found: break
    if found: used.add(found[0]); ct_cands.append(found)
ct_rows,ct_filt=process(ct_cands,'control')
print('controls',len(ct_rows),'filtrees',ct_filt)
# VEX labels lecture seule
vex_state={}; eng=VexEngine(); by_file={}
for b in bars: by_file.setdefault(b['file'],[]).append(b)
for fname,fb in by_file.items():
    rows=[dict(ts=b['ts'],bid_c=b['bc'],ask_c=b['ac'],bid_o=b['bo'],bid_h=b['bh'],bid_l=b['bl'],ask_o=b['ao'],ask_h=b['ah'],ask_l=b['al']) for b in fb]
    res=eng.run(rows)
    for b,stt in zip(fb,res['states']): vex_state[b['ts']]=stt
EXP={'TRANSITION','EXPANSION','EXPANSION_MATURE'}
for rows in (imp_rows,ct_rows):
    for r in rows:
        r['vex_at_det']=vex_state.get(datetime.fromisoformat(r['detect_ts']))
        r['vex_expansion']=r['vex_at_det'] in EXP
for rows,name in ((imp_rows,'ic003s_sequences_impulses.csv'),(ct_rows,'ic003s_sequences_controls.csv')):
    keys=sorted({k for r in rows for k in r})
    with open(OUT/name,'w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=keys); w.writeheader()
        for r in rows: w.writerow({k:r.get(k) for k in keys})
# stats
def med(v): return round(st.median(v),3) if v else None
def cluster_ci(rows,key='net120'):
    by={}
    for r in rows:
        if r.get(key) is not None: by.setdefault(r['detect_ts'][:10],[]).append(r[key])
    days=sorted(by)
    if len(days)<10: return [None,None]
    rng=random.Random(20261206); meds=[]
    for _ in range(2000):
        vals=[]
        for _ in days: vals+=by[days[rng.randrange(len(days))]]
        meds.append(st.median(vals))
    meds.sort(); return [round(meds[int(.025*len(meds))],3),round(meds[int(.975*len(meds))],3)]
def stat(rows,key='net120'):
    v=[r[key] for r in rows if r.get(key) is not None]
    return {'n':len(v),'median':med(v),'ci95':cluster_ci(rows,key),'share_pos':round(sum(1 for x in v if x>0)/len(v),3) if v else None}
from collections import Counter
seq_i=[r for r in imp_rows if r['class']=='RESUMPTION_CONFIRMED']
seq_c=[r for r in ct_rows if r['class']=='RESUMPTION_CONFIRMED']
# difference appariee par echantillon+session (mediane des sequences - mediane temoins confirmes du meme strate) via bootstrap par jour: approche clusters = jours des sequences evenements
diffs=[]
byct={}
for r in seq_c:
    if r.get('net120') is not None: byct.setdefault((r['sample'],r['session'],r['direction']),[]).append(r['net120'])
for r in seq_i:
    pool=byct.get((r['sample'],r['session'],r['direction']),[])
    pool=[x for x in pool if x is not None]
    if pool and r.get('net120') is not None: diffs.append({'day':r['detect_ts'][:10],'diff':r['net120']-st.median(pool)})
def boot_diff(qlo,qhi):
    by={}
    for d in diffs: by.setdefault(d['day'],[]).append(d['diff'])
    days=sorted(by)
    if len(days)<10: return [None,None]
    rng=random.Random(20261206); meds=[]
    for _ in range(2000):
        vals=[]
        for _ in days: vals+=by[days[rng.randrange(len(days))]]
        meds.append(st.median(vals))
    meds.sort(); return [round(meds[int(qlo*len(meds))],3),round(meds[int(qhi*len(meds))],3)]
summary={
 'impulse_candidates_pre_filter':len(imp_candidates),'filtered_out':imp_filt,'impulses_admissible':len(imp_rows),
 'controls_admissible':len(ct_rows),'controls_filtered':ct_filt,
 'impulse_classes':dict(Counter(r['class'] for r in imp_rows)),'control_classes':dict(Counter(r['class'] for r in ct_rows)),
 'sequence_complete_stat':stat(seq_i),'sequence_control_stat':stat(seq_c),
 'follow_immediate_admissible':stat(imp_rows,'follow_net120'),
 'no_resumption_follow':stat([r for r in imp_rows if r['class']!='RESUMPTION_CONFIRMED'],'follow_net120'),
 'diff_vs_control_sequences':{'n_pairs':len(diffs),'median_diff':med([d['diff'] for d in diffs]),'ci95':boot_diff(.025,.975),'ci90':boot_diff(.05,.95)},
 'by_sample_sequence':{s_:stat([r for r in seq_i if r['sample']==s_]) for s_ in ('DEV','VAL','OOS')},
 'by_sample_follow':{s_:stat([r for r in imp_rows if r['sample']==s_],'follow_net120') for s_ in ('DEV','VAL','OOS')},
 'depth_median_confirmed':med([r['max_depth'] for r in seq_i]),'delay_median_bars':med([r['delay_bars'] for r in seq_i if r['delay_bars']]),
 'vex_sequence':{k:stat([r for r in seq_i if r['vex_expansion']==(k=='with_expansion')]) for k in ('with_expansion','without_expansion')},
 'horizons_sequence':{f'net{h}':stat(seq_i,f'net{h}') for h in (30,60,120)},
}
# robustesse: sans top3 |D|, leave-one-day-out
top3=sorted(seq_i,key=lambda r:-abs(r['D_bp']))[:3]
summary['robust_no_top3']=stat([r for r in seq_i if r not in top3])
days=sorted({r['detect_ts'][:10] for r in seq_i if r.get('net120') is not None})
loo=[st.median([r['net120'] for r in seq_i if r.get('net120') is not None and r['detect_ts'][:10]!=d]) for d in days]
summary['loo_median_range']=[round(min(loo),3),round(max(loo),3)] if loo else None
(OUT/'ic003s_summary.json').write_text(json.dumps(summary,indent=1,default=str))
print(json.dumps(summary,indent=1,default=str))
