"""Module 9: machine a 7 etats (spec VEX-005). Transitions interdites:
EXPANSION sans TRANSITION, EXPANSION->CONTRACTION direct, sortie
d'UNKNOWN autrement que vers NORMAL."""
STATES = ["NORMAL","CONTRACTION","TRANSITION","EXPANSION","EXPANSION_MATURE","DECAY","UNKNOWN"]
ALLOWED = {
 "NORMAL": {"CONTRACTION","TRANSITION","UNKNOWN"},
 "CONTRACTION": {"NORMAL","TRANSITION","UNKNOWN"},
 "TRANSITION": {"EXPANSION","NORMAL","UNKNOWN"},
 "EXPANSION": {"EXPANSION_MATURE","DECAY","UNKNOWN"},
 "EXPANSION_MATURE": {"DECAY","UNKNOWN"},
 "DECAY": {"NORMAL","CONTRACTION","UNKNOWN"},
 "UNKNOWN": {"NORMAL"},
}
class StateMachine:
    def __init__(self, cfg):
        self.cfg = cfg; self.state = "UNKNOWN"; self.age = 0
        self.previous = None; self.healthy_streak = 0
    def transition(self, target):
        if target == self.state: self.age += 1; return False
        if target not in ALLOWED[self.state]:
            raise ValueError(f"Transition interdite: {self.state} -> {target}")
        self.previous = self.state; self.state = target; self.age = 0
        return True
    def step(self, obs):
        """obs: dict(score, pct, qualified, mature, healthy, uncertainty_high)."""
        cfg = self.cfg; self.age += 1
        if not obs["healthy"] or obs["uncertainty_high"]:
            if self.state != "UNKNOWN": self.transition("UNKNOWN")
            self.healthy_streak = 0; return self.state
        if self.state == "UNKNOWN":
            self.healthy_streak += 1
            if self.healthy_streak >= cfg.recovery_bars: self.transition("NORMAL")
            return self.state
        s, q = obs["score"], obs["pct"]
        if self.state in ("NORMAL","CONTRACTION"):
            if obs["alarm"]: self.transition("TRANSITION")
            elif q is not None and q <= cfg.q_compression and self.state == "NORMAL":
                self.transition("CONTRACTION")
            elif self.state == "CONTRACTION" and (q is None or q > cfg.q_compression):
                self.transition("NORMAL")
        elif self.state == "TRANSITION":
            if obs["qualified"]: self.transition("EXPANSION")
            elif obs["confirm_expired"]: self.transition("NORMAL")
        elif self.state == "EXPANSION":
            if obs["mature"]: self.transition("EXPANSION_MATURE")
            elif s is not None and s < cfg.score_decay: self.transition("DECAY")
        elif self.state == "EXPANSION_MATURE":
            if s is not None and s < cfg.score_decay: self.transition("DECAY")
        elif self.state == "DECAY":
            if q is not None and q <= cfg.q_compression: self.transition("CONTRACTION")
            elif s is not None and s < cfg.score_decay and (q is None or q <= cfg.q_normal):
                self.transition("NORMAL")
        return self.state
