#!/usr/bin/env python3
"""MA-025 (CI, gele seq585): contrefactuels des paniers stoppes REF-STOP
(mars-sept), construction de SEL-VOL1 sur mars-sept uniquement (seuil =
75e percentile des vol60 d entree REF-A), validation retrospective
inversee sur janvier-fevrier: REF-A, REF-STOP, SEL-VOL1."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd

sys.path.insert(0, 'ci_tools')
from ma023_backtest import simulate, dans_fenetre
from ma024_diag import simulate_variant
OUT = pathlib.Path('docs/checkpoints/MA_025'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 22), b''): h.update(bloc)
    return h.hexdigest()

def resume(paniers):
    f = [p for p in paniers if not p['ouvert']]
    return {'paniers': len(paniers), 'fermes': len(f), 'ouverts': len(paniers) - len(f),
            'pnl_total_bp': float(sum(p['pnl_bp'] for p in paniers)),
            'dd_flottant_min_bp': float(min(p['dd'] for p in paniers)) if paniers else None,
            'dangereux_dd_moins100': int(sum(p['dd'] < -100 for p in paniers)),
            'stops': int(sum(p.get('stop', False) for p in paniers)),
            'positions_totales': int(sum(len(p['pos']) for p in paniers))}

def simulate_volsel(b, seuil_vol):
    mid = (b.bid + b.ask) / 2
    ret30 = (mid / mid.shift(30) - 1) * 10000
    ret3 = (mid / mid.shift(3) - 1) * 10000
    vol60 = (np.log(mid / mid.shift(1)) * 10000).rolling(60).std()
    paniers, cur, refuses = [], None, 0
    for i in range(61, len(b)):
        t = b.index[i]
        prix_bid, prix_ask = float(b.bid.iloc[i]), float(b.ask.iloc[i])
        mm = (prix_bid + prix_ask) / 2
        if (t - b.index[i-1]).total_seconds() > 600:
            if cur is not None:
                s0 = cur['signe']; w0 = sum(p0 for p0, _ in cur['pos']) / len(cur['pos'])
                m0 = float(mid.iloc[i-1]); cur.update({'fin': None, 'pnl_bp': float(s0 * (m0 / w0 - 1) * 10000), 'ouvert': 1, 'stop': False})
                paniers.append(cur); cur = None
            continue
        if cur is not None:
            s = cur['signe']; wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
            flottant = s * (mm / wavg - 1) * 10000
            cur['dd'] = min(cur['dd'], flottant)
            sortie = prix_bid if s > 0 else prix_ask
            gain = s * (sortie / wavg - 1) * 10000
            if gain >= 3.7:
                cur.update({'fin': str(t), 'pnl_bp': float(gain), 'ouvert': 0, 'stop': False})
                paniers.append(cur); cur = None; continue
            if len(cur['pos']) < 14:
                dernier = cur['pos'][-1][0]
                if -s * (mm / dernier - 1) * 10000 >= 7.8:
                    cur['pos'].append((prix_ask if s > 0 else prix_bid, t))
            continue
        if not dans_fenetre(t): continue
        r30, r3 = ret30.iloc[i], ret3.iloc[i]
        if pd.isna(r30) or pd.isna(r3): continue
        s = 0
        if r30 <= -15 and r3 >= 0: s = 1
        elif r30 >= 15 and r3 <= 0: s = -1
        if s:
            if float(vol60.iloc[i]) > seuil_vol:
                refuses += 1; continue
            cur = {'debut': str(t), 'signe': s, 'pos': [(prix_ask if s > 0 else prix_bid, t)], 'dd': 0.0}
    if cur is not None:
        s = cur['signe']; wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
        mm = float(mid.iloc[-1]); cur.update({'fin': None, 'pnl_bp': float(s * (mm / wavg - 1) * 10000), 'ouvert': 1, 'stop': False})
        paniers.append(cur)
    return paniers, refuses

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma025'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'], nom, path=str(tmp), force=True, quiet=True)
        cible = None
        for c in list(tmp.glob(nom + '*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible = p
        assert sha256(cible) == man[nom]['sha256_source'], nom
        frames.append(pd.read_parquet(cible)[['timestamp_utc', 'bid', 'ask']]); cible.unlink()
        print(nom, 'SHA OK', flush=True)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df = df[(df.timestamp_utc >= '2026-01-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    bms = bars[(bars.index >= '2026-03-01')]
    bjf = bars[(bars.index < '2026-03-01')]
    # --- decouverte mars-septembre uniquement
    feat = pd.read_csv('docs/checkpoints/MA_024/REF_A_BASKET_FEATURES.csv')
    seuil = float(feat.vol60_bp.quantile(0.75))
    print('seuil SEL-VOL1 (Q75 mars-sept):', seuil, flush=True)
    # contrefactuels des paniers stoppes REF-STOP mars-septembre
    ps = simulate_variant(bms, 14, -60.0)
    mid = (bms.bid + bms.ask) / 2
    lignes = []
    for x in ps:
        if not x.get('stop'): continue
        t0 = pd.Timestamp(x['debut']); t1 = pd.Timestamp(x['fin']); s = x['signe']
        wavg = sum(p for p, _ in x['pos']) / len(x['pos'])
        fen = mid[(mid.index > t1) & (mid.index <= t1 + pd.Timedelta(hours=48))]
        if len(fen):
            traj = s * (fen / wavg - 1) * 10000
            recup = traj[traj >= 3.7]
            lignes.append({'debut': x['debut'], 'stop_a': x['fin'], 'signe': s, 'n_positions': len(x['pos']),
                           'perte_stop_bp': round(x['pnl_bp'], 1), 'excursion_min_48h_bp': round(float(traj.min()), 1),
                           'recupere_cible_48h': bool(len(recup)),
                           'delai_recuperation_h': round((recup.index[0] - t1).total_seconds() / 3600, 1) if len(recup) else None})
    CF = pd.DataFrame(lignes); CF.to_csv(OUT / 'STOPPED_COUNTERFACTUALS.csv', index=False)
    contrefactuel = {'paniers_stoppes': int(len(CF)),
                     'recuperent_cible_sous_48h': int(CF.recupere_cible_48h.sum()) if len(CF) else 0,
                     'excursion_min_mediane_48h_bp': float(CF.excursion_min_48h_bp.median()) if len(CF) else None,
                     'delai_recuperation_median_h': float(CF.delai_recuperation_h.median()) if len(CF) else None}
    # --- validation janvier-fevrier (ouverte seulement maintenant)
    res = {'seuil_vol60_bp': seuil, 'contrefactuel_stops_mars_sept': contrefactuel, 'jan_fev': {}}
    pa = simulate(bjf, 'A'); res['jan_fev']['REF-A'] = resume(pa)
    pst = simulate_variant(bjf, 14, -60.0); res['jan_fev']['REF-STOP'] = resume(pst)
    pv, refuses = simulate_volsel(bjf, seuil); r = resume(pv); r['entrees_refusees_vol'] = refuses
    res['jan_fev']['SEL-VOL1'] = r
    for nom, pp in (('REF-A', pa), ('REF-STOP', pst), ('SEL-VOL1', pv)):
        pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in pp]).to_csv(OUT / f'PANIERS_JANFEV_{nom}.csv', index=False)
    # controle mars-septembre de SEL-VOL1 (echantillon de decouverte, a titre descriptif)
    pvms, refms = simulate_volsel(bms, seuil); rms = resume(pvms); rms['entrees_refusees_vol'] = refms
    res['mars_sept_descriptif'] = {'SEL-VOL1': rms, 'REF-STOP': resume(ps)}
    (OUT / 'VALIDATION_SUMMARY.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1), flush=True)

if __name__ == '__main__':
    main()
