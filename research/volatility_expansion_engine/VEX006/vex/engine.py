"""Modules 5,7,8,10,13,14 et orchestration: chaîne à vetos VEX-005.
VEX mesure et journalise. Il ne produit AUCUN ordre."""
import hashlib, json, math
from datetime import timedelta
from .config import VexConfig
from .data import data_input, quality_flags, OK, GAP
from . import measures as M
from .state_machine import StateMachine
from .uncertainty import uncertainty
from .execution import execution_status

class VexEngine:
    def __init__(self, cfg: VexConfig = None, instrument="XAUUSD"):
        self.cfg = cfg or VexConfig(); self.cfg.validate()
        self.instrument = instrument

    def run(self, rows):
        cfg = self.cfg
        bars, diag_in = data_input(rows)
        flags = quality_flags(bars, cfg.max_gap_seconds)
        mids = [b.mid for b in bars]
        rets = M.log_returns(mids)
        sm = StateMachine(cfg)
        history = {}          # slot -> [(date, rv)] passes uniquement (borne)
        past_scores = []      # (date, score)
        sorted_scores = []    # valeurs triees (fenetre percentile)
        past_spreads = []
        events, records, states = [], [], []
        last_alarm = -10**9
        cusum = 0.0
        episode = None        # suivi d'expansion en cours
        completed_amplitudes = []  # amplitudes des episodes EXPANSION clos (reference relative de maturite)
        warm = 0
        for t, b in enumerate(bars):
            date = b.ts.date(); slot = b.ts.hour * 12 + b.ts.minute // 5
            seg_start = (t == 0 or flags[t] == GAP)
            if seg_start: warm = 0
            warm += 1
            rv = M.realized_vol(rets, t, cfg.rv_window_bars) if warm > cfg.rv_window_bars else None
            bv = M.bipower_vol(rets, t, cfg.rv_window_bars) if warm > cfg.rv_window_bars else None
            js = M.jump_share(rv, bv); jclass = M.jump_class(js, cfg)
            park = M.parkinson_vol(bars, t, cfg.rv_window_bars)
            slot_hist = history.get(slot, [])
            prof, prof_n = M.seasonal_profile(slot_hist, slot, date, cfg)
            score = (rv / prof) if (rv is not None and prof) else None
            import bisect
            while past_scores and (date - past_scores[0][0]).days > cfg.percentile_days:
                old = past_scores.pop(0)[1]
                i = bisect.bisect_left(sorted_scores, old)
                if i < len(sorted_scores) and sorted_scores[i] == old: sorted_scores.pop(i)
            pct = (bisect.bisect_right(sorted_scores, score) / len(sorted_scores)
                   if (score is not None and len(sorted_scores) >= cfg.pct_min_obs) else None)
            if score is not None and score > 0 and math.isfinite(score):
                cusum = max(0.0, cusum + math.log(score) - cfg.cusum_k)
            else: cusum = 0.0
            logwin = [math.log(v) for v in sorted_scores[-cfg.rv_window_bars:] if v]
            unc, ucomp = uncertainty(flags[max(0, t-cfg.rv_window_bars+1):t+1], rv, park, prof_n, cfg, logwin)
            healthy = flags[t] == OK and score is not None and warm > cfg.warmup_bars
            alarm = (score is not None and score >= cfg.score_on
                     and (t - last_alarm) >= cfg.refractory_bars
                     and (episode is None or episode.get("alarmed") is not True))
            qualified = False; mature = False
            if sm.state == "TRANSITION":
                qualified = (score is not None and score >= cfg.score_hold
                             and jclass != "UNKNOWN_JUMP" and unc <= cfg.uncertainty_max)
            if episode is not None:
                episode["hi"] = max(episode["hi"], b.mid); episode["lo"] = min(episode["lo"], b.mid)
                amp = (episode["hi"] - episode["lo"]) / episode["start_mid"] * 1e4
                episode["amplitude_bp"] = amp
                # maturité relative: l'amplitude a cessé de croître (efficacité en reflux)
                eff = abs(math.log(b.mid / episode["start_mid"])) * 1e4
                amp_pct = (sum(1 for a in completed_amplitudes if a <= amp) / len(completed_amplitudes)
                           if len(completed_amplitudes) >= 5 else None)
                episode["amplitude_percentile"] = amp_pct
                mature = sm.age > cfg.min_state_bars and amp > 0 and (
                    (amp_pct is not None and amp_pct >= cfg.maturity_amplitude_pct)
                    or eff < cfg.efficiency_reflux_ratio * amp)
            prev = sm.state
            obs = dict(score=score, pct=pct, alarm=alarm, qualified=qualified, mature=mature,
                       healthy=healthy, uncertainty_high=unc > cfg.uncertainty_max,
                       confirm_expired=(sm.state == "TRANSITION" and sm.age >= cfg.confirm_bars))
            state = sm.step(obs)
            if state == "TRANSITION" and prev != "TRANSITION":
                last_alarm = t
                episode = {"start": t, "start_mid": b.mid, "hi": b.mid, "lo": b.mid, "alarmed": True, "amplitude_bp": 0.0}
            if state in ("NORMAL", "CONTRACTION", "UNKNOWN"):
                if episode is not None and episode.get("reached_expansion"):
                    completed_amplitudes.append(episode["amplitude_bp"])
                episode = None  # l'episode est clos hors du cluster TRANSITION..DECAY
            if state == "EXPANSION" and prev == "TRANSITION":
                if episode is not None: episode["reached_expansion"] = True
                exec_status, causes = execution_status(b, state, flags[t], past_spreads, cfg)
                eid = hashlib.sha256(f"{self.instrument}|{b.ts.isoformat()}|{cfg.engine_version}|{cfg.hash()}".encode()).hexdigest()[:16]
                ev = {
                    "event_id": f"VEX-{eid}", "timestamp": b.ts.isoformat(), "instrument": self.instrument,
                    "timeframe": cfg.timeframe, "engine_version": cfg.engine_version, "config_hash": cfg.hash(),
                    "state": state, "previous_state": prev,
                    "volatility": {"rv_bp": rv, "bv_bp": bv, "jump_share": js, "jump_class": jclass},
                    "seasonal_score": score, "percentile": pct, "expansion_intensity": score,
                    "persistence": {"age_bars": sm.age,
                                    "realized_amplitude_bp": episode["amplitude_bp"] if episode else None,
                                    "amplitude_percentile": None, "maturity": "FORMING"},
                    "spread": {"current_bp": b.spread_bp, "state_quantile": None},
                    "uncertainty_score": round(unc, 4),
                    "execution_status": exec_status, "execution_causes": causes,
                    "directional": "NOT_EVALUATED",
                    "diagnostics": {"flag": flags[t], "cusum_reference": round(cusum, 4),
                                    "profile_obs": prof_n, "uncertainty_components": ucomp,
                                    "past_episodes_n": len(completed_amplitudes),
                                    "past_amplitude_median_bp": (sorted(completed_amplitudes)[len(completed_amplitudes)//2] if completed_amplitudes else None)}}
                events.append(ev)
                records.append(dict(kind="EVENT", **ev))
            elif state == "TRANSITION" and prev != "TRANSITION":
                records.append(dict(kind="DETECTION", timestamp=b.ts.isoformat(), state=state,
                                    seasonal_score=score, jump_class=jclass))
            if prev != state:
                records.append(dict(kind="STATE_CHANGE", timestamp=b.ts.isoformat(),
                                    **{"from": prev, "to": state}))
            if not healthy and state == "UNKNOWN":
                records.append(dict(kind="UNKNOWN", timestamp=b.ts.isoformat(), flag=flags[t],
                                    score_available=score is not None))
            states.append(state)
            slot_list = history.setdefault(slot, [])
            slot_list.append((date, slot, rv))
            if len(slot_list) > cfg.profile_days + 40: del slot_list[:len(slot_list) - cfg.profile_days - 40]
            if score is not None:
                past_scores.append((date, score))
                import bisect as _b; _b.insort(sorted_scores, score)
            if b.spread_bp is not None: past_spreads.append(b.spread_bp)
        return {"events": events, "records": records, "states": states,
                "input_diagnostics": diag_in, "bars": len(bars),
                "config_hash": cfg.hash(), "engine_version": cfg.engine_version}

def to_jsonl(records):
    return "\n".join(json.dumps(r, sort_keys=True) for r in records)
