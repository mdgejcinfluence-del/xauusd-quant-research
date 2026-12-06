"""Module 12: incertitude en 4 composantes (VEX-005). Pondérations égales
par défaut = choix de conception TO_CALIBRATE, jamais présentées
comme découvertes."""
import math
def uncertainty(flags_window, rv, park, profile_n, cfg, logscores_window):
    u1 = sum(1 for f in flags_window if f != "OK") / max(1, len(flags_window))
    u2 = min(1.0, abs(rv - park) / rv) if (rv and park) else (0.5 if rv is not None else 1.0)
    u3 = 0.0 if profile_n >= cfg.profile_min_obs else 1.0 - (profile_n or 0) / cfg.profile_min_obs
    vals = [x for x in logscores_window if x is not None]
    if len(vals) >= 10:
        m = sum(vals)/len(vals); sd = math.sqrt(sum((x-m)**2 for x in vals)/len(vals))
        u4 = min(1.0, sd / 1.0)
    else: u4 = 0.5
    u = max(u1, 0.25*u1 + 0.25*u2 + 0.25*u3 + 0.25*u4 + 0.5*max(u1, u3))
    return min(1.0, u), {"u1_quality": u1, "u2_disagreement": u2, "u3_completeness": u3, "u4_volofvol": u4}
