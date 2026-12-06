"""Configuration VEX v1. Valeurs par defaut issues du protocole fige
VEX-004 (etiquetees NON OPTIMISEES). Les parametres marques
TO_CALIBRATE n'ont pas de source empirique: procedure de plateau
(VEX-005 VEX_CONFIGURATION_SPECIFICATION)."""
from dataclasses import dataclass, field, asdict
import hashlib, json

@dataclass
class VexConfig:
    timeframe: str = "M5"
    rv_window_bars: int = 12            # etude VEX-004 (60 min en M5)
    profile_days: int = 60              # protocole fige
    profile_min_obs: int = 10           # protocole fige
    percentile_days: int = 20           # protocole fige
    pct_min_obs: int = 500              # protocole fige (barres)
    score_on: float = 2.0               # definition d'evenement de l'etude
    score_hold: float = 1.5             # hysteresis (conception VEX-005)
    score_decay: float = 1.0            # retour sous 1,0 mesure dans l'etude
    refractory_bars: int = 12           # protocole fige (1 h en M5)
    jump_share_max: float = 0.5         # protocole fige
    q_compression: float = 0.20         # conception (percentile relatif)
    q_normal: float = 0.50              # conception
    maturity_amplitude_pct: float = 0.80  # conception (relatif)
    efficiency_reflux_ratio: float = 0.35  # TO_CALIBRATE: reflux d'efficacite (etait code en dur en VEX-006, corrige VEX-007)
    max_gap_seconds: int = 600          # protocole fige (trou > 10 min)
    degraded_slots_enabled: bool = False  # observation etude, NON universel
    degraded_slot_start_hour: int = 21
    degraded_slot_end_hour: int = 23
    spread_quantile_block: float = 0.99  # a definir par deploiement mesure
    uncertainty_max: float = 0.70       # TO_CALIBRATE (plateau, vecteurs)
    confirm_bars: int = 3               # TO_CALIBRATE
    min_state_bars: int = 6             # TO_CALIBRATE
    unknown_max_bars: int = 12          # conception
    recovery_bars: int = 3              # conception
    warmup_bars: int = 12               # conception
    cusum_k: float = 0.25               # journal comparatif seulement
    cusum_h: float = 1.0                # ne declenche rien
    direction_enabled: bool = False     # D10 non tranchee
    engine_version: str = "VEX-1.0.0"
    TO_CALIBRATE = ("uncertainty_max", "confirm_bars", "min_state_bars", "efficiency_reflux_ratio")

    def hash(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:16]

    def validate(self):
        errs = []
        if self.rv_window_bars < 3: errs.append("rv_window_bars>=3")
        if not (0 < self.score_decay < self.score_hold < self.score_on): errs.append("score_decay<score_hold<score_on")
        if not (0 <= self.jump_share_max <= 1): errs.append("jump_share_max dans [0,1]")
        if not (0 < self.uncertainty_max <= 1): errs.append("uncertainty_max dans (0,1]")
        if errs: raise ValueError("Configuration invalide: " + "; ".join(errs))
