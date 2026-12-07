"""Vérification indépendante de l'échelle de prix et du fuseau Dukascopy.
Échelle: pour chaque diviseur candidat, on compare les prix Dukascopy décodés à une série de
référence indépendante (minutes appariées). Le bon diviseur donne un écart médian de quelques
dizaines de bp au plus entre fournisseurs; un mauvais diviseur donne un écart de plusieurs ordres
de grandeur. Statut VERIFIED seulement si l'écart est faible ET nettement meilleur que les alternatives.
Fuseau: frontières de week-end (dernier tick du vendredi, premier tick du dimanche) en UTC,
comparées à la référence dont l'horloge UTC est déjà établie."""
import statistics as st

def scale_candidates():
    return (100, 1000, 100000)

def evaluate_scale(matched_pairs_by_scale, verified_max_bp=25.0):
    """matched_pairs_by_scale: {scale: [(duka_price, ref_price), ...]} -> verdict documenté."""
    stats={}
    for scale, pairs in matched_pairs_by_scale.items():
        if len(pairs)<100: stats[scale]={"n":len(pairs),"median_abs_diff_bp":None}; continue
        diffs=[abs(a-b)/b*1e4 for a,b in pairs if b>0]
        stats[scale]={"n":len(pairs),"median_abs_diff_bp":round(st.median(diffs),2),
                      "p90_abs_diff_bp":round(sorted(diffs)[int(.9*len(diffs))],2)}
    valid=[s for s,v in stats.items() if v["median_abs_diff_bp"] is not None and v["median_abs_diff_bp"]<=verified_max_bp]
    verdict="PRICE_SCALE_UNVERIFIED"
    chosen=None
    if valid:
        chosen=min(valid, key=lambda s: stats[s]["median_abs_diff_bp"])
        others=[v["median_abs_diff_bp"] for s,v in stats.items() if s!=chosen and v["median_abs_diff_bp"] is not None]
        if others and min(others) > 10*max(stats[chosen]["median_abs_diff_bp"],0.01): verdict="PRICE_SCALE_VERIFIED"
    return {"stats":stats,"chosen_scale":chosen,"verdict":verdict}

def weekend_boundaries(tick_ms_sorted):
    """Repère les interruptions >12h: retourne (fin, reprise) en ms epoch pour la plus longue."""
    best=None
    for a,b in zip(tick_ms_sorted, tick_ms_sorted[1:]):
        if best is None or b-a>best[1]-best[0]: best=(a,b)
    return best

def minute_presence_shift_test(duka_minutes_ms, ref_minutes_ms, max_shift_h=12):
    """Test de fuseau robuste: pour chaque decalage horaire candidat, compte les minutes communes.
    Le vrai fuseau maximise les recouvrements; un decalage d'1h ou plus le reduit nettement."""
    ref=set(ref_minutes_ms); duka=list(duka_minutes_ms)
    scores={}
    for h in range(-max_shift_h, max_shift_h+1):
        sh=h*3600000; scores[h]=sum(1 for t in duka if t+sh in ref)
    best=max(scores, key=scores.get)
    base=scores.get(0,0)
    return {"best_shift_hours":best,"matches_at_0":base,"matches_at_best":scores[best],
            "status":"TIMEZONE_CONSISTENT_UTC" if best==0 and base>0 else "TIMEZONE_UNVERIFIED","scores":scores}

def compare_weekend_boundaries(duka_ticks_ms, ref_minutes_ms):
    d=weekend_boundaries(sorted(duka_ticks_ms)); r=weekend_boundaries(sorted(ref_minutes_ms))
    if not d or not r: return {"status":"TIMEZONE_UNVERIFIED","reason":"donnees insuffisantes"}
    delta_h=round(abs(d[0]-r[0])/3600000,2)
    return {"duka_last_before_gap_ms":d[0],"duka_first_after_gap_ms":d[1],
            "ref_last_before_gap_ms":r[0],"ref_first_after_gap_ms":r[1],
            "delta_close_hours":delta_h,
            "status":"TIMEZONE_CONSISTENT_UTC" if delta_h<=2 else "TIMEZONE_UNVERIFIED"}
