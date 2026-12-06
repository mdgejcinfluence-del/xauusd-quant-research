#!/usr/bin/env python3
"""PANEL-C1 probe: does Dukascopy serve BID_candles_day_1.bi5 (monthly files)?
Tries several URL patterns, decodes 24-byte candle records, reports sanity.
NO signal computation."""
import json, lzma, pathlib, struct, sys, urllib.request
CODES = {'GBPUSD':'GBPUSD','AUDUSD':'AUDUSD','USDCAD':'USDCAD','USDCHF':'USDCHF',
 'NZDUSD':'NZDUSD','JPN225':'JPNIDXJPY','UK100':'GBRIDXGBP','FRA40':'FRAIDXEUR',
 'AUS200':'AUSIDXAUD','XAGUSD':'XAGUSD'}
OUT = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/panel_c1_data'); OUT.mkdir(parents=True, exist_ok=True)
def fetch(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r:
            return r.read()
    except Exception as e:
        return None
res={}
for nom,code in CODES.items():
    tries={}
    for label,url in [
        ('month_day1','https://datafeed.dukascopy.com/datafeed/%s/2024/00/BID_candles_day_1.bi5'%code),
        ('month_day1_2007','https://datafeed.dukascopy.com/datafeed/%s/2007/00/BID_candles_day_1.bi5'%code),
    ]:
        brut=fetch(url)
        if not brut: tries[label]={'ok':False}; continue
        try:
            dec=lzma.decompress(brut); n=len(dec)//24
            rec=struct.unpack('>5if', dec[:24]) if n else None
            tries[label]={'ok':True,'bytes':len(brut),'records':n,'first_record':rec}
        except Exception as e:
            tries[label]={'ok':False,'err':type(e).__name__,'bytes':len(brut)}
    res[nom]=tries; print(nom, tries, flush=True)
(OUT/'PROBE_D1.json').write_text(json.dumps(res,indent=1,default=str))
