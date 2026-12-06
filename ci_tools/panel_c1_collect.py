#!/usr/bin/env python3
"""PANEL-C1 collecte D1 Dukascopy (officiel, fichiers mensuels day_1).
Aucun signal calcule. Ecrit CSV par instrument + inventaire mensuel."""
import json, lzma, pathlib, struct, sys, time, urllib.request, datetime as dt
CODES = {'GBPUSD':'GBPUSD','AUDUSD':'AUDUSD','USDCAD':'USDCAD','USDCHF':'USDCHF',
 'NZDUSD':'NZDUSD','JPN225':'JPNIDXJPY','UK100':'GBRIDXGBP','FRA40':'FRAIDXEUR',
 'AUS200':'AUSIDXAUD','XAGUSD':'XAGUSD'}
DIV = {'GBPUSD':100000,'AUDUSD':100000,'USDCAD':100000,'USDCHF':100000,'NZDUSD':100000,
 'JPN225':1000,'UK100':1000,'FRA40':1000,'AUS200':1000,'XAGUSD':1000}
NOM = sys.argv[1]; CODE = CODES[NOM]
Y0, Y1 = int(sys.argv[2]), int(sys.argv[3])
OUT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/panel_c1_data'); OUT.mkdir(parents=True, exist_ok=True)
def fetch(url):
    for essai in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 META-ALPHA-research'}), timeout=25) as r:
                return r.read()
        except Exception:
            time.sleep(3*(essai+1))
    return None
rows=[]; inv={}
debut, fin = dt.date(Y0,1,1), dt.date(Y1,6,1) if Y1>=2026 else dt.date(Y1,12,1)
cur = debut
while cur <= fin:
    url=f'https://datafeed.dukascopy.com/datafeed/{CODE}/{cur.year}/{cur.month-1:02d}/BID_candles_day_1.bi5'
    brut=fetch(url); stat={'present':False}
    if brut:
        try:
            dec=lzma.decompress(brut); n=len(dec)//24; stat={'present': n>0, 'records': n}
            for i in range(n):
                off,o,c,l,h,v = struct.unpack('>5if', dec[i*24:(i+1)*24])
                ts = dt.datetime(cur.year,cur.month,1,tzinfo=dt.timezone.utc)+dt.timedelta(seconds=off)
                rows.append((ts.date().isoformat(), o/DIV[NOM], c/DIV[NOM], l/DIV[NOM], h/DIV[NOM]))
        except Exception as e:
            stat={'present':False,'err':type(e).__name__}
    inv[f'{cur.year}-{cur.month:02d}']=stat
    cur = dt.date(cur.year+ (cur.month==12), cur.month%12+1, 1)
rows.sort()
with open(OUT/f'D1_{NOM}_{Y0}_{Y1}.csv','w') as f:
    f.write('date,open,close,low,high\n')
    for r in rows: f.write(','.join(str(x) for x in r)+'\n')
(OUT/f'INV_{NOM}_{Y0}_{Y1}.json').write_text(json.dumps({'instrument':NOM,'code':CODE,'bloc':f'{Y0}_{Y1}','mois':inv,
  'mois_presents':sum(1 for v in inv.values() if v['present']), 'premier':rows[0][0] if rows else None,
  'dernier':rows[-1][0] if rows else None,'jours':len(rows)}, indent=1))
print(NOM, 'jours', len(rows), rows[0][0] if rows else None, rows[-1][0] if rows else None, flush=True)
