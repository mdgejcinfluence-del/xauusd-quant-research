"""Agregation de barres (convention: seau aligne sur l horloge UTC, OHLC premier/max/min/dernier)."""
def resample(bars, minutes):
    out={}
    for b in bars:
        ts=b["ts"]; key=ts.replace(minute=ts.minute//minutes*minutes, second=0, microsecond=0)
        if key not in out: out[key]=dict(ts=key,open=b["open"],high=b["high"],low=b["low"],close=b["close"],volume=b.get("volume",0.0),n=1,
                                         bid_c=b.get("bid_c"),ask_c=b.get("ask_c"))
        else:
            o=out[key]; o["high"]=max(o["high"],b["high"]); o["low"]=min(o["low"],b["low"]); o["close"]=b["close"]; o["volume"]+=b.get("volume",0.0); o["n"]+=1
            o["bid_c"]=b.get("bid_c"); o["ask_c"]=b.get("ask_c")
    return [out[k] for k in sorted(out)]
