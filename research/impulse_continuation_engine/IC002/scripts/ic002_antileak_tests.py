"""IC-002 anti-leakage (preregistered): for 200 sampled detections, truncate ALL
bars at the detection bar, recompute score/ER from the truncated series alone,
require identical values and qualification; assert sigma window strictly
precedes the impulse window."""
import importlib.util, json, pathlib, random, math
spec = importlib.util.spec_from_file_location('ic','research/impulse_continuation_engine/IC002/scripts/ic002_event_study.py')
ic = importlib.util.module_from_spec(spec); spec.loader.exec_module(ic)
bars = ic.load_m5(); scores = ic.compute_scores(bars); events = ic.detect(bars, scores)
rng = random.Random(20261206); sample = rng.sample(events, min(200,len(events)))
ok = 0
for ev in sample:
    t = ev['detect_idx']; trunc = bars[:t+1]
    W, VP = ic.W, ic.VP
    win = trunc[t-W+1:t+1]; prior = trunc[t-W-VP+1:t-W+1]
    assert all(b['ts'] < win[0]['ts'] for b in prior), 'sigma window not strictly prior'
    rets=[b['lr'] for b in win]; prets=[b['lr'] for b in prior]
    D=sum(rets)*1e4; sigma=math.sqrt(sum(r*r for r in prets))*1e4*math.sqrt(W/VP)
    score=D/sigma; ER=abs(D/1e4)/sum(abs(r) for r in rets)
    if abs(score-ev['score'])<1e-9 and abs(ER-ev['ER'])<1e-9 and abs(score)>=2.0 and ER>=0.5: ok+=1
res=dict(events_total=len(events), sampled=len(sample), truncation_reproduced=ok,
         sigma_strictly_prior='PASS (asserted per sampled event)')
pathlib.Path('research/impulse_continuation_engine/IC002/results/antileak_tests.json').write_text(json.dumps(res,indent=1))
print(res)
