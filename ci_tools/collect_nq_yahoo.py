#!/usr/bin/env python3
"""ETUDE-VOLUME-001: collecte NQ=F (futures Nasdaq, CME) via API Yahoo chart.
Barres 5 min avec volume, fenetre max ~60 j. Ecrit CSV + inventaire.
Aucune strategie: collecte de donnees uniquement."""
import json, pathlib, sys, time, urllib.request
import pandas as pd
O = pathlib.Path('research/external_strategy_discovery/ETUDE_VOLUME'); O.mkdir(parents=True, exist_ok=True)
url = ("https://query1.finance.yahoo.com/v8/finance/chart/NQ=F"
       "?interval=5m&range=60d&includePrePost=false")
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (META-ALPHA research data study)'})
brut = None
for essai in range(5):
    try:
        with urllib.request.urlopen(req, timeout=60) as r: brut = r.read()
        break
    except Exception as e:
        print("essai", essai, "echec", e, flush=True); time.sleep(10*(essai+1))
if brut is None:
    (O/'inventaire_nq.json').write_text(json.dumps({'statut':'ECHEC_TELECHARGEMENT'}))
    sys.exit(1)
d = json.loads(brut)
res = d['chart']['result'][0]
ts = res['timestamp']; q = res['indicators']['quote'][0]
D = pd.DataFrame({'ts_utc': pd.to_datetime(ts, unit='s', utc=True),
                  'o': q['open'], 'h': q['high'], 'l': q['low'], 'c': q['close'], 'volume': q['volume']}).dropna()
D.to_csv(O/'NQ_yahoo_5m.csv', index=False)
info = {'statut':'OK', 'barres': int(len(D)), 'debut': str(D.ts_utc.min()), 'fin': str(D.ts_utc.max()),
        'jours_uniques': int(D.ts_utc.dt.date.nunique()), 'volume_nul_pct': round(float((D.volume<=0).mean()*100),2)}
(O/'inventaire_nq.json').write_text(json.dumps(info, indent=1))
print(info)
