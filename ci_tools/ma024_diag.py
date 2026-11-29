#!/usr/bin/env python3
"""MA-024 (CI, gele seq583): attribution CAP/STOP de REF-C et anatomie
pre-entree des paniers REF-A dangereux vs normaux, mars-septembre 2026
certifies. References gelees non modifiees (resultats importes de MA-023)."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd

sys.path.insert(0, 'ci_tools')
from ma023_backtest import simulate, dans_fenetre  # meme moteur et meme fenetre saisonniere
OUT = pathlib.Path('docs/checkpoints/MA_024'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = ['part_000343.parquet', 'part_000344.parquet', 'part_000345.parquet', 'part_000346.parquet', 'part_000347.parquet', 'part_000348.parquet']

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 22), b''): h.update(bloc)
    return h.hexdigest()

def simulate_variant(b, maxpos, stop_bp):
    """Meme moteur que ma023.simulate, parametres de gestion explicites."""
    import ma023_backtest as m
    orig = m.MAXPOS
    # reutilisation: on duplique la logique via les constantes du module
    mid = (b.bid + b.ask) / 2
    ret30 = (mid / mid.shift(30) - 1) * 10000
    ret3 = (mid / mid.shift(3) - 1) * 10000
    paniers, cur = [], None
    for i in range(31, len(b)):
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
            stop = stop_bp is not None and flottant <= stop_bp
            if gain >= 3.7 or stop:
                cur.update({'fin': str(t), 'pnl_bp': float(gain), 'ouvert': 0, 'stop': bool(stop)})
                paniers.append(cur); cur = None; continue
            if len(cur['pos']) < maxpos:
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
        if s: cur = {'debut': str(t), 'signe': s, 'pos': [(prix_ask if s > 0 else prix_bid, t)], 'dd': 0.0}
    if cur is not None:
        s = cur['signe']; wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
        mm = float(mid.iloc[-1]); cur.update({'fin': None, 'pnl_bp': float(s * (mm / wavg - 1) * 10000), 'ouvert': 1, 'stop': False})
        paniers.append(cur)
    return paniers

def resume(paniers):
    f = [p for p in paniers if not p['ouvert']]
    return {'paniers': len(paniers), 'fermes': len(f), 'ouverts': len(paniers) - len(f),
            'pnl_total_bp': float(sum(p['pnl_bp'] for p in paniers)),
            'dd_flottant_min_bp': float(min(p['dd'] for p in paniers)) if paniers else None,
            'stops': int(sum(p.get('stop', False) for p in paniers)),
            'positions_totales': int(sum(len(p['pos']) for p in paniers))}

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma024'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'], nom, path=str(tmp), force=True, quiet=True)
        cible = None
        for c in list(tmp.glob(nom + '*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible = p
        assert sha256(cible) == man[nom]['sha256_source'], nom
        d = pd.read_parquet(cible); frames.append(d[['timestamp_utc', 'bid', 'ask']]); cible.unlink()
        print(nom, 'SHA OK', flush=True)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df = df[(df.timestamp_utc >= '2026-03-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    resultats = {}
    for nom, mp, st in (('REF-CAP', 5, None), ('REF-STOP', 14, -60.0)):
        p = simulate_variant(bars, mp, st)
        resultats[nom] = resume(p)
        pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in p]).to_csv(OUT / f'PANIERS_{nom}.csv', index=False)
        print(nom, json.dumps(resultats[nom]), flush=True)
    # anatomie pre-entree des paniers REF-A (repris de MA-023, meme moteur)
    pa = simulate(bars, 'A')
    mid = (bars.bid + bars.ask) / 2
    ret = {h: (mid / mid.shift(h) - 1) * 10000 for h in (3, 30, 60)}
    logr = np.log(mid / mid.shift(1)) * 10000
    vol60 = logr.rolling(60).std(); sma60 = mid.rolling(60).mean()
    lignes = []
    for x in pa:
        t = pd.Timestamp(x['debut']); i = bars.index.get_loc(t); s = x['signe']
        lignes.append({'debut': x['debut'], 'signe': s, 'pnl_bp': x['pnl_bp'], 'dd_bp': x['dd'], 'ouvert': x['ouvert'], 'n_positions': len(x['pos']),
                       'ret30_signe': float(s * ret[30].iloc[i]), 'ret3_signe': float(s * ret[3].iloc[i]),
                       'vol60_bp': float(vol60.iloc[i]), 'dist_sma60_signee': float(s * (mid.iloc[i] / sma60.iloc[i] - 1) * 10000)})
    P = pd.DataFrame(lignes); P.to_csv(OUT / 'REF_A_BASKET_FEATURES.csv', index=False)
    groupes = {'dangereux_dd<-100': P[P.dd_bp < -100], 'normaux': P[(P.dd_bp >= -100) & (P.ouvert == 0)], 'ouverts': P[P.ouvert == 1]}
    stats = {g: {'n': int(len(d)), **{k: float(d[k].median()) for k in ('ret30_signe', 'ret3_signe', 'vol60_bp', 'dist_sma60_signee', 'n_positions')}} for g, d in groupes.items()}
    resultats['groupes_REF_A'] = stats
    (OUT / 'DIAGNOSTIC_SUMMARY.json').write_text(json.dumps(resultats, indent=1, ensure_ascii=False))
    print(json.dumps(stats, indent=1), flush=True)

if __name__ == '__main__':
    main()
