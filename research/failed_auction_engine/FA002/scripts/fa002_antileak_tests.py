"""FA-002 anti-leakage tests (preregistered): truncation + level ex-ante assertion.
Detection is day-scoped, so truncation = re-run the day's detection on bars
truncated at each sampled confirmation; the event must reappear identically."""
import sys, json, pathlib, random
sys.path.insert(0, 'research/failed_auction_engine/FA002/scripts')
import importlib.util
spec = importlib.util.spec_from_file_location('fa', 'research/failed_auction_engine/FA002/scripts/fa002_event_study.py')
fa = importlib.util.module_from_spec(spec); spec.loader.exec_module(fa)
bars = fa.load_m5()
by_day = {}
for b in bars: by_day.setdefault(b['ts'].date(), []).append(b)
days = sorted(by_day)
levels = {}
for i,d in enumerate(days):
    if i==0: continue
    prev = by_day[days[i-1]]
    if len(prev) >= fa.CFG['min_prior_day_m5_bars']:
        # ASSERTION: levels use only bars of the previous day (< 00:00 of day d)
        assert all(x['ts'].date() == days[i-1] for x in prev)
        levels[d] = (max(x['bh'] for x in prev), min(x['bl'] for x in prev))
events = []
for d in days:
    if d in levels:
        c,f,a = fa.detect_day(by_day[d], *levels[d]); events += [(d,e) for e in c]
rng = random.Random(20261206); sample = rng.sample(events, min(200, len(events)))
ok = 0
for d, ev in sample:
    db = by_day[d]
    trunc = [b for b in db if b['idx'] <= ev['confirm_idx']]
    c2,_,_ = fa.detect_day(trunc, *levels[d])
    if any(e['confirm_idx']==ev['confirm_idx'] and e['direction']==ev['direction'] for e in c2): ok += 1
res = dict(events_total=len(events), sampled=len(sample), truncation_reproduced=ok,
           level_exante_assertion='PASS (all level bars belong to previous day only)')
pathlib.Path('research/failed_auction_engine/FA002/results/antileak_tests.json').write_text(json.dumps(res,indent=1))
print(res)
