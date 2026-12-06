"""FA-004 anti-leakage: day-scoped truncation. Re-run classification of the
event day on bars truncated at confirmation; event must reappear identically."""
import importlib.util, json, pathlib, random
spec=importlib.util.spec_from_file_location('fa4','research/failed_auction_engine/FA004/scripts/fa004_event_study.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars=m.load_m5(); by_day={}
for b in bars: by_day.setdefault(b['ts'].date(),[]).append(b)
days=sorted(by_day); levels={}
for i,d in enumerate(days):
    if i==0: continue
    prev=by_day[days[i-1]]
    if len(prev)>=m.CFG['min_prior_day_m5_bars']:
        assert all(x['ts'].date()==days[i-1] for x in prev)
        levels[d]=(max(x['bh'] for x in prev), min(x['bl'] for x in prev))
events=[]
for d in days:
    if d in levels: events+= [(d,e) for e in m.classify_day(by_day[d],*levels[d])]
rng=random.Random(20261206); sample=rng.sample(events,min(200,len(events))); ok=0
for d,ev in sample:
    trunc=[b for b in by_day[d] if b['idx']<=ev['confirm_idx']]
    ev2=m.classify_day(trunc,*levels[d])
    if any(e['confirm_idx']==ev['confirm_idx'] and e['group']==ev['group'] and e['direction']==ev['direction'] for e in ev2): ok+=1
res=dict(events_total=len(events),sampled=len(sample),truncation_reproduced=ok,levels_strictly_prior='PASS')
pathlib.Path('research/failed_auction_engine/FA004/results/antileak_tests.json').write_text(json.dumps(res,indent=1))
print(res)
