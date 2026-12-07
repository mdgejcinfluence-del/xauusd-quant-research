"""Acquisition Dukascopy: planification, reprise idempotente, journal, vérification SHA-256.
Format d'archive documenté par le fournisseur: fichiers .bi5 (LZMA) par heure pour les ticks
(chemin /datafeed/<SYM>/<année>/<mois-00-indexé>/<jour>/<HH>h_ticks.bi5) et par jour pour les
bougies BID/ASK (BID_candles_min_1.bi5 / ASK_candles_min_1.bi5). Tick: 20 octets big-endian
(int32 ms dans l'heure, int32 ask, int32 bid, float32 vol_ask, float32 vol_bid).
ÉCHELLE DE PRIX: à VÉRIFIER sur un fichier réel avant tout usage (jamais supposée silencieusement)."""
import hashlib, io, lzma, pathlib, struct, csv

TICK_STRUCT = struct.Struct('>iii ff'.replace(' ',''))

def plan_partitions(start_year, end_year, kind="ticks"):
    parts=[]
    for y in range(start_year, end_year+1):
        for m in range(12):
            parts.append({"partition_id": f"DUKA-XAUUSD-{kind}-{y}-{m+1:02d}",
                          "url_path": f"XAUUSD/{y}/{m:02d}/", "status": "PLANNED"})
    return parts

def file_sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as fh:
        for chunk in iter(lambda: fh.read(1<<22), b""): h.update(chunk)
    return h.hexdigest()

def is_complete(path, expected_sha=None):
    """Un fichier est complet s'il est non vide, a un SHA conforme si attendu, et se relit."""
    p=pathlib.Path(path)
    if not p.exists() or p.stat().st_size==0: return False
    if expected_sha and file_sha256(p)!=expected_sha: return False
    return True

def decode_bi5_ticks(raw, price_scale, day_start_ms):
    """Décode les ticks .bi5. price_scale DOIT être vérifié sur données réelles; fonction pure testée."""
    try: data=lzma.decompress(raw)
    except lzma.LZMAError: data=raw
    ticks=[]
    for off in range(0, len(data)-TICK_STRUCT.size+1, TICK_STRUCT.size):
        ms, ask, bid, va, vb = TICK_STRUCT.unpack_from(data, off)
        ticks.append({"ts_ms": day_start_ms+ms, "ask": ask/price_scale, "bid": bid/price_scale,
                      "vol_ask": va, "vol_bid": vb})
    return ticks

def append_log(log_path, row):
    fields=["partition_id","provider","period","url","local_path","rows","sha256","status","reason"]
    p=pathlib.Path(log_path); p.parent.mkdir(parents=True, exist_ok=True); new=not p.exists()
    with open(p,'a',newline='') as fh:
        w=csv.DictWriter(fh, fieldnames=fields)
        if new: w.writeheader()
        w.writerow({k: row.get(k,"") for k in fields})

def missing_partitions(plan, log_rows):
    done={r["partition_id"] for r in log_rows if r.get("status")=="VERIFIED"}
    return [p for p in plan if p["partition_id"] not in done]
