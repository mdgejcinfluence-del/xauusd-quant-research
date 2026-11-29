#!/usr/bin/env python3
"""MA-028: SECOND MOTEUR INDEPENDANT de REF-C. Implementation ecrite
separement (boucle sur tableaux NumPy, etat explicite), n important
AUCUNE fonction de decision du moteur d origine. Compare ses decisions
a celles du moteur original (importe uniquement comme reference a
verifier) sur les memes barres certifiees mars-septembre 2026."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_028'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(3, 9)]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 22), b''): h.update(bloc)
    return h.hexdigest()

def moteur_independant(bid, ask, temps):
    """REF-C reimplementee: etat explicite, aucun code partage."""
    n = len(bid); mid = (bid + ask) / 2.0
    ret30 = np.full(n, np.nan); ret3 = np.full(n, np.nan)
    ret30[30:] = (mid[30:] / mid[:-30] - 1) * 10000
    ret3[3:] = (mid[3:] / mid[:-3] - 1) * 10000
    paniers = []; etat = None
    for i in range(n):
        t = temps[i]
        if etat is not None and (t - temps[i-1]).total_seconds() > 600:
            s, entrees = etat
            pm = float(np.mean(entrees))
            paniers.append({'debut': str(etat_debut), 'signe': int(s), 'n_positions': len(entrees),
                            'pnl_bp': float(s * (mid[i-1] / pm - 1) * 10000), 'dd': float(dd_min),
                            'ouvert': 1, 'stop': False, 'fin': None})
            etat = None
            continue
        if etat is not None:
            s, entrees = etat
            pm = float(np.mean(entrees))
            flottant = s * (mid[i] / pm - 1) * 10000
            if flottant < dd_min: dd_min = flottant
            prix_sortie = bid[i] if s > 0 else ask[i]
            gain = s * (prix_sortie / pm - 1) * 10000
            if gain >= 3.7 or flottant <= -60.0:
                paniers.append({'debut': str(etat_debut), 'signe': int(s), 'n_positions': len(entrees),
                                'pnl_bp': float(gain), 'dd': float(dd_min), 'ouvert': 0,
                                'stop': bool(flottant <= -60.0 and gain < 3.7), 'fin': str(t)})
                etat = None; continue
            if len(entrees) < 5:
                if -s * (mid[i] / entrees[-1] - 1) * 10000 >= 7.8:
                    entrees.append(float(ask[i] if s > 0 else bid[i]))
            continue
        if i < 31: continue
        decalage = 3 if pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') else 2
        if not (4 <= t.hour + decalage < 19): continue
        if np.isnan(ret30[i]) or np.isnan(ret3[i]): continue
        s = 0
        if ret30[i] <= -15 and ret3[i] >= 0: s = 1
        elif ret30[i] >= 15 and ret3[i] <= 0: s = -1
        if s:
            etat = (s, [float(ask[i] if s > 0 else bid[i])]); etat_debut = t; dd_min = 0.0
    if etat is not None:
        s, entrees = etat; pm = float(np.mean(entrees))
        paniers.append({'debut': str(etat_debut), 'signe': int(s), 'n_positions': len(entrees),
                        'pnl_bp': float(s * (mid[-1] / pm - 1) * 10000), 'dd': float(dd_min), 'ouvert': 1, 'stop': False, 'fin': None})
    return paniers

def main():
    sys.path.insert(0, 'ci_tools')
    from ma023_backtest import simulate
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma028'); tmp.mkdir(exist_ok=True)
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
    df = df[(df.timestamp_utc >= '2026-03-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    original = simulate(bars, 'C')
    indep = moteur_independant(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index)
    O = pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in original])
    I = pd.DataFrame(indep)
    lignes, divergences = [], 0
    if len(O) == len(I):
        for j in range(len(O)):
            o, q = O.iloc[j], I.iloc[j]
            memes = (o.debut == q.debut and o.signe == q.signe and o.n_positions == q.n_positions
                     and abs(o.pnl_bp - q.pnl_bp) < 0.05 and o.ouvert == q.ouvert)
            if not memes: divergences += 1
            lignes.append({'rang': j, 'debut': o.debut, 'signe': int(o.signe), 'positions_original': int(o.n_positions),
                           'positions_independant': int(q.n_positions), 'pnl_original': round(float(o.pnl_bp), 2),
                           'pnl_independant': round(float(q.pnl_bp), 2), 'concordance': bool(memes)})
    comp = {'paniers_original': int(len(O)), 'paniers_independant': int(len(I)),
            'pnl_original_bp': float(O.pnl_bp.sum()), 'pnl_independant_bp': float(I.pnl_bp.sum()),
            'dd_original_bp': float(O.dd.min()), 'dd_independant_bp': float(I.dd.min()),
            'divergences': int(divergences)}
    pd.DataFrame(lignes).to_csv(OUT / 'ENGINE_COMPARISON.csv', index=False)
    (OUT / 'ENGINE_COMPARISON_SUMMARY.json').write_text(json.dumps(comp, indent=1))
    print(json.dumps(comp, indent=1), flush=True)

if __name__ == '__main__':
    main()
