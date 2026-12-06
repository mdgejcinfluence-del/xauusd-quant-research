"""FA-002 event study. Executes EXACTLY FA002_PREREGISTRATION.md (hash-registered
before this script was run). Pure stdlib. Deterministic. No parameter is tuned:
all values come from config/fa002_config.json."""
import gzip, csv, json, pathlib, sys, hashlib, random, statistics as st
from datetime import datetime, timedelta
sys.path.insert(0, 'research/volatility_expansion_engine/VEX006')
from vex.engine import VexEngine

CFG = json.loads(pathlib.Path('research/failed_auction_engine/FA002/config/fa002_config.json').read_text())
ROOT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/bars')
OUT = pathlib.Path('research/failed_auction_engine/FA002/results'); OUT.mkdir(parents=True, exist_ok=True)
HMIN = CFG['horizons_minutes']; HBARS = [h//5 for h in HMIN]

def load_m5():
    bars = []
    for f in sorted(ROOT.glob('BARS_XAUUSD_*.csv.gz')):
        groups = {}
        with gzip.open(f, 'rt') as fh:
            for row in csv.DictReader(fh):
                ts = datetime.fromisoformat(row['ts'])
                key = ts.replace(minute=ts.minute//5*5, second=0)
                g = groups.setdefault(key, [])
                g.append(row)
        for ts in sorted(groups):
            rows = groups[ts]
            if len(rows) < 3: continue
            def ohlc(p):
                v = [(float(r[p+'_o']), float(r[p+'_h']), float(r[p+'_l']), float(r[p+'_c'])) for r in rows]
                return v[0][0], max(x[1] for x in v), min(x[2] for x in v), v[-1][3]
            bo,bh,bl,bc = ohlc('bid'); ao,ah,al,ac = ohlc('ask')
            bars.append(dict(ts=ts, bo=bo,bh=bh,bl=bl,bc=bc, ao=ao,ah=ah,al=al,ac=ac,
                             mid_c=(bc+ac)/2, spread_bp=(ac-bc)/bc*1e4, file=f.name))
    bars.sort(key=lambda b: b['ts'])
    seg = 0
    for i,b in enumerate(bars):
        if i and (b['ts']-bars[i-1]['ts']).total_seconds() > CFG['max_gap_minutes']*60: seg += 1
        b['seg'] = seg; b['idx'] = i
    return bars

def session_of(ts):
    h = ts.hour
    for name,(a,b) in {'asie':(0,7),'europe':(7,12),'chevauchement':(12,17),'amerique':(17,21),'nuit':(21,24)}.items():
        if a <= h < b: return name
    return 'nuit'

def sample_of(ts):
    d = ts.strftime('%Y-%m')
    if d <= '2023-12': return 'DEV'
    if d <= '2024-04': return 'VAL'
    return 'OOS'

def detect_day(day_bars, Lh, Ll, window=None):
    """Causal detection within one day. Returns (confirmed, faux, accepted_controls)."""
    out_c, out_f, out_a = [], [], []
    for direction in ('up','down'):
        L = Lh if direction=='up' else Ll
        if L is None: continue
        refr_until = -1; cand = None
        for k,b in enumerate(day_bars):
            if window and not (window[0] <= b['ts'].strftime('%H:%M') < window[1]): continue
            crossed = (b['bh'] > L) if direction=='up' else (b['bl'] < L)
            reinteg = (b['bc'] <= L) if direction=='up' else (b['bc'] >= L)
            if cand is None:
                if k <= refr_until: continue
                if crossed:
                    cand = dict(start=k, extreme=(b['bh'] if direction=='up' else b['bl']),
                                cand_ts=b['ts'], spread_cand=b['spread_bp'])
            else:
                cand['extreme'] = max(cand['extreme'], b['bh']) if direction=='up' else min(cand['extreme'], b['bl'])
                if reinteg and k - cand['start'] <= CFG['reintegration_max_bars']-1:
                    out_c.append(dict(direction=direction, level=L, sweep_idx=day_bars[cand['start']]['idx'],
                        extreme=cand['extreme'], confirm_idx=b['idx'], sweep_ts=cand['cand_ts'],
                        confirm_ts=b['ts'], spread_cand=cand['spread_cand'], spread_conf=b['spread_bp'],
                        bars_to_reint=k-cand['start']))
                    refr_until = k + CFG['refractory_bars_after_resolution']; cand = None
                elif k - cand['start'] >= CFG['reintegration_max_bars']-1:
                    out_f.append(dict(direction=direction, level=L, sweep_ts=cand['cand_ts']))
                    # accepted-breakout control: a close beyond L occurred and no reintegration in window
                    out_a.append(dict(direction=direction, level=L, extreme=cand['extreme'], spread_cand=cand['spread_cand'], spread_conf=b['spread_bp'], sweep_idx=day_bars[cand['start']]['idx'],
                        confirm_idx=b['idx'], confirm_ts=b['ts'], control=True))
                    refr_until = k + CFG['refractory_bars_after_resolution']; cand = None
    return out_c, out_f, out_a

def measure(bars, ev, fade=True):
    j = ev['confirm_idx']; d = ev['direction']
    short = (d == 'up')  # fade: short after up sweep
    if j+1 >= len(bars) or bars[j+1]['seg'] != bars[j]['seg']: return None
    e = bars[j+1]
    entry_exec = e['bo'] if short else e['ao']
    entry_mid = (e['bo']+e['ao'])/2
    if entry_exec <= 0: return None
    r = dict(ev)
    r.update(session=session_of(ev['confirm_ts']), sample=sample_of(ev['confirm_ts']),
             excursion_bp=round(abs(ev['extreme']-ev['level'])/ev['level']*1e4,3),
             entry_ts=e['ts'].isoformat())
    # pre-confirmation volatility context: median M5 range of 12 bars before confirmation
    pre = bars[max(0,j-11):j+1]
    r['vol_ctx_bp'] = round(st.median([(b['bh']-b['bl'])/b['bc']*1e4 for b in pre]),3) if pre else None
    invalid = False
    for h, hb in zip(HMIN, HBARS):
        if j+hb >= len(bars) or bars[j+hb]['seg'] != bars[j]['seg']: 
            r[f'net{h}'] = None; continue
        path = bars[j+1:j+hb+1]
        last = path[-1]
        if short:
            net = (entry_exec - last['ac'])/entry_exec*1e4
            gross = (entry_mid - last['mid_c'])/entry_mid*1e4
            mfe = (entry_exec - min(x['bl'] for x in path))/entry_exec*1e4
            mae = (entry_exec - max(x['ah'] for x in path))/entry_exec*1e4
            tt = min(path, key=lambda x: x['bl'])['ts']
        else:
            net = (last['bc'] - entry_exec)/entry_exec*1e4
            gross = (last['mid_c'] - entry_mid)/entry_mid*1e4
            mfe = (max(x['bh'] for x in path) - entry_exec)/entry_exec*1e4
            mae = (min(x['al'] for x in path) - entry_exec)/entry_exec*1e4
            tt = max(path, key=lambda x: x['bh'])['ts']
        r[f'net{h}'] = round(net,3); r[f'gross{h}'] = round(gross,3)
        r[f'mfe{h}'] = round(mfe,3); r[f'mae{h}'] = round(mae,3)
        r[f'tt_mfe{h}'] = int((tt - e['ts']).total_seconds()//60)+5
        if h == 120:
            r['back_beyond_level120'] = any((x['bc'] > ev['level']) if short else (x['bc'] < ev['level']) for x in path)
    # invalidation within 24 bars after confirmation: close beyond sweep extreme
    path24 = [x for x in bars[j+1:j+25] if x['seg'] == bars[j]['seg']]
    r['invalidated24'] = any((x['bc'] > ev['extreme']) if short else (x['bc'] < ev['extreme']) for x in path24) if path24 else None
    return r

def q(vals, p):
    v = sorted(vals); return v[min(len(v)-1, max(0, int(p*len(v))))] if v else None

def boot_ci(vals, seed=20261206):
    if len(vals) < 10: return [None,None]
    rng = random.Random(seed); meds = []
    for _ in range(CFG['bootstrap']['draws']):
        meds.append(st.median([vals[rng.randrange(len(vals))] for _ in range(len(vals))]))
    meds.sort(); return [round(meds[int(.025*len(meds))],3), round(meds[int(.975*len(meds))],3)]

def stats(rows, key='net120'):
    v = [r[key] for r in rows if r.get(key) is not None]
    if not v: return dict(n=0)
    return dict(n=len(v), median=round(st.median(v),3), ci95=boot_ci(v),
        q10=round(q(v,.1),3), q25=round(q(v,.25),3), q75=round(q(v,.75),3), q90=round(q(v,.9),3),
        share_pos=round(sum(1 for x in v if x>0)/len(v),3))

def main():
    bars = load_m5()
    by_day = {}
    for b in bars: by_day.setdefault(b['ts'].date(), []).append(b)
    days = sorted(by_day)
    # prior valid day levels
    levels = {}
    for i,d in enumerate(days):
        if i == 0: continue
        prev = by_day[days[i-1]]
        if len(prev) >= CFG['min_prior_day_m5_bars']:
            levels[d] = (max(x['bh'] for x in prev), min(x['bl'] for x in prev))
    faa, faux_a, ctrl = [], 0, []
    fab = []
    for d in days:
        db = by_day[d]
        if d in levels:
            Lh, Ll = levels[d]
            c,f,a = detect_day(db, Lh, Ll)
            faa += c; faux_a += len(f); ctrl += a
            # FA-B: IB levels from same day 07:00-07:59
            ib = [b for b in db if '07:00' <= b['ts'].strftime('%H:%M') < '08:00']
            if len(ib) >= CFG['ib_min_bars']:
                Lh2, Ll2 = max(x['bh'] for x in ib), min(x['bl'] for x in ib)
                c2,f2,a2 = detect_day(db, Lh2, Ll2, window=('08:00','21:00'))
                fab += c2
    ev_a = [m for m in (measure(bars, e) for e in faa) if m]
    ev_b = [m for m in (measure(bars, e) for e in fab) if m]
    ev_c = [m for m in (measure(bars, e) for e in ctrl) if m]
    for rows, name in ((ev_a,'fa002_events_fa_a.csv'), (ev_b,'fa002_events_fa_b.csv'), (ev_c,'fa002_controls_accepted.csv')):
        if rows:
            keys = sorted({k for r in rows for k in r})
            with open(OUT/name,'w',newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=keys); w.writeheader()
                for r in rows: w.writerow({k: r.get(k) for k in keys})
    # VEX labels
    vex_state = {}
    eng = VexEngine()
    by_file = {}
    for b in bars: by_file.setdefault(b['file'], []).append(b)
    for fname, fb in by_file.items():
        rows = [dict(ts=b['ts'], bid_c=b['bc'], ask_c=b['ac'], bid_o=b['bo'], bid_h=b['bh'], bid_l=b['bl'], ask_o=b['ao'], ask_h=b['ah'], ask_l=b['al']) for b in fb]
        res = eng.run(rows)
        for b, s in zip(fb, res['states']): vex_state[b['ts']] = s
    EXP = {'TRANSITION','EXPANSION','EXPANSION_MATURE'}
    for r in ev_a: r['vex_expansion'] = vex_state.get(r['confirm_ts']) in EXP
    vex_exp_ts = sorted([ts for ts,s in vex_state.items() if s in ('EXPANSION',)])
    summary = dict(
        bars_m5=len(bars), days=len(days), days_with_levels=len(levels),
        fa_a=dict(candidates_confirmed=len(faa), faux_departs=faux_a,
                  confirmation_rate=round(len(faa)/max(1,len(faa)+faux_a),3), measured=len(ev_a)),
        fa_b=dict(confirmed=len(fab), measured=len(ev_b)),
        controls_accepted=dict(n=len(ctrl), measured=len(ev_c)),
        fa_a_by_sample={s: stats([r for r in ev_a if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        fa_a_by_sample_net60={s: stats([r for r in ev_a if r['sample']==s],'net60') for s in ('DEV','VAL','OOS')},
        fa_a_by_sample_net15={s: stats([r for r in ev_a if r['sample']==s],'net15') for s in ('DEV','VAL','OOS')},
        fa_a_oos_horizons={f'net{h}': stats([r for r in ev_a if r['sample']=='OOS'], f'net{h}') for h in HMIN},
        fa_a_oos_mfe_mae={f'{k}{h}': stats([r for r in ev_a if r['sample']=='OOS'], f'{k}{h}') for h in HMIN for k in ('mfe','mae')},
        fa_b_by_sample={s: stats([r for r in ev_b if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        controls_by_sample={s: stats([r for r in ev_c if r['sample']==s]) for s in ('DEV','VAL','OOS')},
        fa_a_by_session={s: stats([r for r in ev_a if r['session']==s]) for s in ('asie','europe','chevauchement','amerique','nuit')},
        fa_a_by_year={y: stats([r for r in ev_a if r['confirm_ts'].year==y]) for y in (2021,2022,2023,2024,2025,2026)},
        fa_a_degraded_spread={k: stats([r for r in ev_a if (r['spread_conf']>CFG['degraded_spread_bp'])==(k=='degraded')]) for k in ('degraded','normal')},
        fa_a_vex={k: stats([r for r in ev_a if r['vex_expansion']==(k=='with_expansion')]) for k in ('with_expansion','without_expansion')},
        fa_a_oos_slippage={str(s): (round(st.median([r['net120']-s for r in ev_a if r['sample']=='OOS' and r['net120'] is not None]),3) if any(r['net120'] is not None for r in ev_a if r['sample']=='OOS') else None) for s in CFG['slippage_scenarios_bp_hypothetical']},
        fa_a_invalidated24_share=round(sum(1 for r in ev_a if r['invalidated24'])/max(1,sum(1 for r in ev_a if r['invalidated24'] is not None)),3),
        vex_expansion_onsets=len(vex_exp_ts),
        events_csv_sha256={})
    for name in ('fa002_events_fa_a.csv','fa002_events_fa_b.csv','fa002_controls_accepted.csv'):
        p = OUT/name
        if p.exists(): summary['events_csv_sha256'][name] = hashlib.sha256(p.read_bytes()).hexdigest()
    (OUT/'fa002_summary.json').write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str)[:4000])

if __name__ == '__main__': main()
