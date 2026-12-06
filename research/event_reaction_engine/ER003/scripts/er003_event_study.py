#!/usr/bin/env python3
"""ER-003 etude evenementielle preenregistree (analyse, pas un systeme de trading).
Protocole: ER002_PREREGISTRATION (5e12ef92) + amendement v1.1 ER-003. Stdlib uniquement."""
import gzip, glob, csv, json, math, random, statistics as st
from datetime import datetime, timedelta
from collections import defaultdict

BASE='docs/checkpoints/PROGRAMME_EDGE/bars/'
OUT='research/event_reaction_engine/ER003/results/'
SEED=20261206

# --- chargement M1: ts -> (mid_close, bid_close, ask_close, frozen) ---
bars={}
for f in sorted(glob.glob(BASE+'BARS_XAUUSD_*.csv.gz')):
    with gzip.open(f,'rt') as fh:
        next(fh)
        for l in fh:
            p=l.split(',')
            ts=datetime.fromisoformat(p[0])
            bidc,askc,bido=float(p[4]),float(p[8]),float(p[1])
            bars[ts]=((bidc+askc)/2, bidc, askc, bidc==bido)
print('bars', len(bars))

def mid(ts): 
    b=bars.get(ts); return b[0] if b else None
def move_bp(t_start, minutes):
    a,b=mid(t_start), mid(t_start+timedelta(minutes=minutes))
    if a is None or b is None: return None
    return (b-a)/a*10000

# mouvements 15 min aux heures de publication (12:30 / 13:30 UTC) par jour
cand_times=[(12,30),(13,30)]
day_moves={}  # (date, hh,mm) -> bp
for (h,m) in cand_times:
    for ts in bars:
        pass
# construction efficace: iterer les jours presents
days=sorted({ts.date() for ts in bars})
for d in days:
    for (h,m) in cand_times:
        t0=datetime(d.year,d.month,d.day,h,m)
        v=move_bp(t0-timedelta(minutes=1),15)  # fenetre [t0, t0+15) approximee par closes t0-1 -> t0+14
        # definition stricte: mid(close t0+14)/mid(close t0-1)
        if v is not None: day_moves[(d,h,m)]=v

def ref_threshold(d,h,m):
    vals=[]
    dd=d-timedelta(days=1)
    while len(vals)<60 and (d-dd).days<1200:
        if dd.weekday()<5 and (dd,h,m) in day_moves: vals.append(abs(day_moves[(dd,h,m)]))
        dd-=timedelta(days=1)
    if len(vals)<40: return None
    return 1.5*st.median(vals)

def frozen_frac(t0, minutes=30):
    vals=[bars[t0+timedelta(minutes=i)][3] for i in range(minutes) if t0+timedelta(minutes=i) in bars]
    if len(vals)<minutes*0.9: return None
    return sum(vals)/len(vals)

def vol24(t0):
    s=0.0; n=0; prev=None
    for i in range(1440,0,-1):
        b=bars.get(t0-timedelta(minutes=i))
        if b:
            if prev is not None: s+=abs(b[0]-prev)/prev*10000; n+=1
            prev=b[0]
    return s if n>1000 else None

def trajectory(t0, impulse):
    """t0 = instant publication. Entree +15 (executable), horizons +30/+60/+120 depuis publication."""
    s=1 if impulse>0 else -1
    te=t0+timedelta(minutes=15)
    be=bars.get(te); 
    if be is None: return None
    entry = be[2] if s>0 else be[1]   # ask si long, bid si short
    entry_mid=be[0]
    res={'dir':s,'impulse_bp':impulse}
    path=[]
    for i in range(15,121):
        b=bars.get(t0+timedelta(minutes=i))
        if b is None: return None
        path.append(s*(b[0]-entry_mid)/entry_mid*10000)
    res['mfe']=max(path); res['mae']=min(path)
    for H in (30,60,120):
        bx=bars.get(t0+timedelta(minutes=H))
        gross=s*(bx[0]-entry_mid)/entry_mid*10000
        exitp=bx[1] if s>0 else bx[2]
        net=(exitp-entry)/entry*10000*s
        res[f'gross{H}']=gross; res[f'net{H}']=net
    res['spread_entry_bp']=(be[2]-be[1])/be[0]*10000
    sp=[(bars[t0+timedelta(minutes=i)][2]-bars[t0+timedelta(minutes=i)][1])/bars[t0+timedelta(minutes=i)][0]*10000 for i in range(15,31) if t0+timedelta(minutes=i) in bars]
    res['spread_post_bp']=st.median(sp) if sp else None
    sp0=[(bars[t0+timedelta(minutes=i)][2]-bars[t0+timedelta(minutes=i)][1])/bars[t0+timedelta(minutes=i)][0]*10000 for i in range(0,16) if t0+timedelta(minutes=i) in bars]
    res['spread_release_bp']=st.median(sp0) if sp0 else None
    return res

# --- evenements ---
events=[]
with open('research/event_reaction_engine/ER003/ER003_FROZEN_EVENT_CALENDAR.csv') as f:
    for r in csv.DictReader(f):
        t0=datetime.fromisoformat(r['release_utc'])
        events.append({'id':r['event_id'],'type':r['type'],'t0':t0})
event_days={e['t0'].date() for e in events}
sample={'excluded_frozen':[], 'no_impulse':[], 'no_reference':[], 'missing_window':[], 'events':[]}
for e in events:
    t0=e['t0']
    ff=frozen_frac(t0)
    if ff is None: sample['missing_window'].append(e['id']); continue
    if ff>0.20: sample['excluded_frozen'].append(e['id']); continue
    imp=day_moves.get((t0.date(),t0.hour,t0.minute))
    if imp is None: sample['missing_window'].append(e['id']); continue
    th=ref_threshold(t0.date(),t0.hour,t0.minute)
    if th is None: sample['no_reference'].append(e['id']); continue
    e['threshold']=th; e['impulse_raw']=imp; e['frozen_frac']=ff
    if abs(imp)<th: sample['no_impulse'].append(e['id']); continue
    tr=trajectory(t0,imp)
    if tr is None: sample['missing_window'].append(e['id']); continue
    e.update(tr); e['vol24']=vol24(t0)
    sample['events'].append(e)
print('events retained', len(sample['events']), 'no_impulse', len(sample['no_impulse']), 'frozen', len(sample['excluded_frozen']), 'missing', len(sample['missing_window']), 'noref', len(sample['no_reference']))

# --- temoins ordinaires ---
controls=[]
for (d,h,m),imp in sorted(day_moves.items()):
    if d in event_days: continue
    if any(abs((d-ed).days)<=1 for ed in event_days): continue
    dt=datetime(d.year,d.month,d.day,h,m)
    if frozen_frac(dt) is None or frozen_frac(dt)>0.20: continue
    th=ref_threshold(d,h,m)
    if th is None or abs(imp)<th: continue
    tr=trajectory(dt,imp)
    if tr is None: continue
    c={'date':d.isoformat(),'time':f'{h:02d}:{m:02d}','vol24':vol24(dt)}; c.update(tr)
    controls.append(c)
print('control candidates', len(controls))

# appariement 3:1: meme signe, heure +-30min (meme heure de publication), |impulse| proche, vol24 tercile
vols=sorted(c['vol24'] for c in controls if c['vol24'] is not None)
def tercile(v):
    if v is None: return None
    return 0 if v<vols[len(vols)//3] else (1 if v<vols[2*len(vols)//3] else 2)
used=set(); pairs=[]
for e in sorted(sample['events'], key=lambda x:x['t0']):
    cands=[]
    for i,c in enumerate(controls):
        if i in used or c['dir']!=e['dir']: continue
        if tercile(c['vol24'])!=tercile(e['vol24']): continue
        if abs(abs(c['impulse_bp'])-abs(e['impulse_bp']))>0.35*abs(e['impulse_bp']): continue
        cands.append((abs(abs(c['impulse_bp'])-abs(e['impulse_bp'])), i, c))
    cands.sort(key=lambda x:x[0])
    chosen=cands[:3]
    for _,i,c in chosen: used.add(i)
    pairs.append({'event':e,'controls':[c for _,_,c in chosen]})
print('events with 3 controls', sum(1 for p in pairs if len(p['controls'])==3), '/', len(pairs))

# --- metriques ---
def med(v): return st.median(v) if v else None
ev=[p['event'] for p in pairs]
ct=[c for p in pairs for c in p['controls']]
cluster_diff=[(p['event']['net120']-med([c['net120'] for c in p['controls']])) if p['controls'] else None for p in pairs]
cluster_gross=[(p['event']['gross120']-med([c['gross120'] for c in p['controls']])) if p['controls'] else None for p in pairs]
cluster_diff_v=[x for x in cluster_diff if x is not None]; cluster_gross_v=[x for x in cluster_gross if x is not None]
rng=random.Random(SEED)
def boot_ci(vals, qlo, qhi, n=10000):
    meds=[]
    for _ in range(n):
        meds.append(st.median([vals[rng.randrange(len(vals))] for _ in vals]))
    meds.sort(); return meds[int(qlo*n)], meds[int(qhi*n)]
res={
 'n_events_retained':len(ev), 'n_no_impulse':len(sample['no_impulse']), 'n_excluded_frozen':len(sample['excluded_frozen']),
 'n_missing_window':len(sample['missing_window']), 'n_pairs_full':sum(1 for p in pairs if len(p['controls'])==3),
 'event_net120_median':med([e['net120'] for e in ev]), 'control_net120_median':med([c['net120'] for c in ct]),
 'event_gross120_median':med([e['gross120'] for e in ev]),
 'cluster_diff_median':med(cluster_diff_v), 'cluster_diff_ci95':boot_ci(cluster_diff_v,0.025,0.975), 'cluster_diff_ci90':boot_ci(cluster_diff_v,0.05,0.95),
 'cluster_gross_median':med(cluster_gross_v),
 'event_continuation_rate':sum(1 for e in ev if e['net120']>0)/len(ev) if ev else None,
 'control_continuation_rate':sum(1 for c in ct if c['net120']>0)/len(ct) if ct else None,
 'event_mfe_median':med([e['mfe'] for e in ev]), 'event_mae_median':med([e['mae'] for e in ev]),
 'control_mfe_median':med([c['mfe'] for c in ct]), 'control_mae_median':med([c['mae'] for c in ct]),
 'dissipation_median':med([-e['gross120']/abs(e['impulse_bp']) for e in ev]),
 'spread_release_median':med([e['spread_release_bp'] for e in ev]), 'spread_post_median':med([e['spread_post_bp'] for e in ev]),
 'spread_entry_median':med([e['spread_entry_bp'] for e in ev]),
 'by_type':{}, 'by_period':{},
}
for typ in ('NFP','CPI'):
    v=[e for e in ev if e['type']==typ]
    res['by_type'][typ]={'n':len(v),'net120_median':med([e['net120'] for e in v]),'continuation':(sum(1 for e in v if e['net120']>0)/len(v) if v else None)}
for name,cond in [('DEV_2021_2023',lambda e:e['t0'].year<=2023),('VAL_2024_2025',lambda e:e['t0'].year in (2024,2025)),('OOS_2026',lambda e:e['t0'].year==2026)]:
    idx=[i for i,p in enumerate(pairs) if cond(p['event'])]
    res['by_period'][name]={'n_events':len(idx),'cluster_diff_median':med([cluster_diff[i] for i in idx if cluster_diff[i] is not None]) if idx else None,'event_net120_median':med([pairs[i]['event']['net120'] for i in idx]) if idx else None}
# sensibilite: sans les 3 plus grosses impulsions
order=sorted(range(len(pairs)), key=lambda i:-abs(pairs[i]['event']['impulse_bp']))
keep=[i for i in range(len(pairs)) if i not in order[:3]]
res['robust_no_top3_impulse']={'n':len(keep),'cluster_diff_median':med([cluster_diff[i] for i in keep if cluster_diff[i] is not None])}
res['loo_cluster_diff_range']=[min(med([x for j,x in enumerate(cluster_diff_v) if j!=i]) for i in range(len(cluster_diff_v))), max(med([x for j,x in enumerate(cluster_diff_v) if j!=i]) for i in range(len(cluster_diff_v)))] if len(cluster_diff_v)>2 else None
json.dump(res, open(OUT+'er003_summary.json','w'), indent=1, default=str)
with open(OUT+'er003_events.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['event_id','type','release_utc','impulse_bp','threshold','net120','gross120','mfe','mae','spread_post_bp','n_controls','cluster_diff'])
    for p,d in zip(pairs, cluster_diff+ [None]*(len(pairs)-len(cluster_diff))):
        e=p['event']; w.writerow([e['id'],e['type'],e['t0'].isoformat(),round(e['impulse_bp'],2),round(e['threshold'],2),round(e['net120'],2),round(e['gross120'],2),round(e['mfe'],2),round(e['mae'],2),round(e['spread_post_bp'],2) if e['spread_post_bp'] else '',len(p['controls']), round(d,2) if d is not None else ''])
json.dump({k:v for k,v in sample.items() if k!='events'}, open(OUT+'er003_exclusions.json','w'), indent=1)
print(json.dumps(res, indent=1, default=str))
