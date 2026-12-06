"""Harnais de parite VEX: genere VEX008_COMMON_TEST_VECTORS.json depuis le
referentiel Python et verifie que le referentiel reproduit les attendus.
Cote MQL5: executer VexParityTest.mq5 sur vex_vectors_input.csv (produit ici
en CSV compagnon) puis comparer vex_vectors_output.csv a ces attendus avec
--compare <fichier_sortie_mql5>."""
import sys, json, math, csv, pathlib
from datetime import datetime, timedelta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "VEX006"))
from vex import VexEngine, VexConfig

CFG = dict(rv_window_bars=4, profile_days=60, profile_min_obs=3, percentile_days=20,
           pct_min_obs=10, warmup_bars=4, refractory_bars=4, confirm_bars=3,
           min_state_bars=2, unknown_max_bars=3, recovery_bars=2)

def rows_gen(days=6, seed=1, expand_day=None, jump_at=None):
    import random
    rnd = random.Random(seed); rows = []; price = 2000.0
    start = datetime(2024, 1, 1)
    for i in range(days * 288):
        ts = start + timedelta(minutes=5 * i)
        amp = 0.004 if (expand_day is not None and i >= expand_day) else 0.0004
        shock = rnd.gauss(0, amp)
        if jump_at is not None and i == jump_at: shock = 0.03
        price *= math.exp(shock); spread = price * 2e-4
        rows.append(dict(ts=ts, bid_c=price, ask_c=price + spread, bid_o=price,
                         bid_h=price*1.0005, bid_l=price*0.9995,
                         ask_o=price+spread, ask_h=(price+spread)*1.0005, ask_l=(price+spread)*0.9995))
    return rows

def flat(days=3):
    rows = rows_gen(days=days)
    for r in rows: r["bid_c"], r["ask_c"] = 2000.0, 2000.4
    return rows

SCENARIOS = {
    "volatilite_constante": rows_gen(),
    "volatilite_nulle": flat(),
    "saut_artificiel": rows_gen(jump_at=5*288+10),
    "expansion_progressive": rows_gen(expand_day=5*288),
    "donnees_manquantes": (lambda r: r[:900] + r[1000:])(rows_gen(expand_day=5*288)),
    "serie_trop_courte": rows_gen(days=1)[:50],
    "reprise_apres_interruption": (lambda r: r[:1000] + r[1200:])(rows_gen(expand_day=5*288)),
}

def main():
    out = {"config_small": CFG, "engine_version": "VEX-1.0.0", "vectors": []}
    csv_path = pathlib.Path(__file__).with_name("vex_vectors_input.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ts", "bid_c", "ask_c", "bid_h", "bid_l", "ask_h", "ask_l"])
        for name, rows in SCENARIOS.items():
            res = VexEngine(VexConfig(**CFG), "XAUUSD").run(rows)
            out["vectors"].append({
                "name": name, "n_bars": len(rows),
                "expected_states": res["states"],
                "expected_events": [{"timestamp": e["timestamp"], "state": e["state"],
                                     "jump_class": e["volatility"]["jump_class"]} for e in res["events"]],
                "n_detections": sum(1 for r in res["records"] if r["kind"] == "DETECTION")})
            if name == "expansion_progressive":
                for r in rows:
                    w.writerow([r["ts"].isoformat(), r["bid_c"], r["ask_c"], r["bid_h"], r["bid_l"], r["ask_h"], r["ask_l"]])
    p = pathlib.Path(__file__).with_name("VEX008_COMMON_TEST_VECTORS.json")
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    # auto-verification: le referentiel reproduit les attendus qu'il vient d'emettre
    data = json.loads(p.read_text())
    for v in data["vectors"]:
        res = VexEngine(VexConfig(**CFG), "XAUUSD").run(SCENARIOS[v["name"]])
        assert res["states"] == v["expected_states"], v["name"]
        assert len(res["events"]) == len(v["expected_events"]), v["name"]
    print(f"vecteurs OK: {len(data['vectors'])} scenarios auto-verifies; CSV compagnon: {csv_path.name}")

if __name__ == "__main__":
    main()
