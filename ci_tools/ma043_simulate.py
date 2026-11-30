#!/usr/bin/env python3
"""MA-043 Mode B: simulation offline sur proxy Dukascopy (partitions
certifiees aout-septembre 2026; simulation septembre, le statement
commence le 30 septembre: recouvrement quasi nul, declare)."""
import json, pathlib, sys, zipfile
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma039_baskets import sha256
from ma043_engine import simuler_dca

OUT = pathlib.Path('docs/checkpoints/MA_043'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = ['part_000347.parquet', 'part_000348.parquet']

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma043'); tmp.mkdir(exist_ok=True)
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
    df = df[(df.timestamp_utc >= '2026-08-25') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    for nom, trail in [('SIM_BASE', False), ('SIM_TRAIL', True)]:
        p, logs = simuler_dca(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, trail=trail)
        P = pd.DataFrame(p); P = P[P.debut >= '2026-09-01']
        P.to_csv(OUT / f'PANIERS_{nom}.csv', index=False)
        pd.DataFrame(logs).to_csv(OUT / f'LOGS_{nom}.csv', index=False)
        F = P[P.ouvert == 0]
        print(nom, 'paniers septembre:', len(P), 'net USD lot 0,01:', round(float(F.pnl_usd.sum()), 2), flush=True)
    # Ecart de cotation proxy vs prix HFM du 30 septembre (seule journee commune)
    T = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time'])
    T = T[T.open_time.dt.strftime('%Y-%m-%d') == '2026-09-30']
    ecarts = []
    mid = (bars.bid + bars.ask) / 2
    for _, r in T.iterrows():
        t_utc = r.open_time - pd.Timedelta(hours=3)
        if len(bars) and bars.index[0] <= t_utc <= bars.index[-1]:
            px = mid.iloc[mid.index.get_indexer([t_utc], method='nearest')[0]]
            ecarts.append(abs(r.open_price - px))
    (OUT / 'QUOTE_GAP.json').write_text(json.dumps({'positions_communes_30sept': len(ecarts),
        'ecart_absolu_median_usd': float(pd.Series(ecarts).median()) if ecarts else None,
        'ecart_absolu_p90_usd': float(pd.Series(ecarts).quantile(0.9)) if ecarts else None}, indent=1))
    print('ecarts cotation:', ecarts[:5], flush=True)

if __name__ == '__main__':
    import traceback
    try: main()
    except Exception:
        (OUT / 'CI_ERROR_LOG.txt').write_text(traceback.format_exc()); raise
