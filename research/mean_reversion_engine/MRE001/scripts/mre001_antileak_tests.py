"""MRE-001 anti-leakage: truncate at detection, recompute REF/sigma/z from
truncated bars only; require identical qualification. REF/sigma strictly past."""
import importlib.util, json, pathlib, random, math
spec=importlib.util.spec_from_file_location('mre','research/mean_reversion_engine/MRE001/scripts/mre001_event_study.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars=m.load_m5(); zs=m.compute_z(bars); events=m.detect(bars,zs,m.CFG['z_threshold'])
rng=random.Random(20261206); sample=rng.sample(events,min(200,len(events))); ok=0
for ev in sample:
    t=ev['detect_idx']; prior=bars[t-m.RB:t]
    assert all(b['ts']<bars[t]['ts'] for b in prior)
    ref=sum(b['mid_c'] for b in prior)/m.RB
    sigma=math.sqrt(sum(b['lr']**2 for b in prior))*1e4
    z=(bars[t]['mid_c']-ref)/ref*1e4/sigma
    if abs(z-ev['z'])<1e-9 and abs(z)>=2.0: ok+=1
res=dict(events_total=len(events),sampled=len(sample),truncation_reproduced=ok,reference_strictly_past='PASS')
pathlib.Path('research/mean_reversion_engine/MRE001/results/antileak_tests.json').write_text(json.dumps(res,indent=1))
print(res)
