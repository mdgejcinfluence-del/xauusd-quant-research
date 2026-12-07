"""Risk Manager deterministe, independant, autorite absolue de refus.
Aucun moteur ni coordinateur ne peut le contourner: toute proposition passe par check_proposal.
Comportement securise: information manquante, limite inconnue, conflit ou arret d'urgence => REFUSED."""
class RiskManager:
    def __init__(self, profile):
        """profile: dict avec limites explicites (None = inconnu => refus securise)."""
        self.p=profile; self.emergency_stop=False
    def check_proposal(self, proposal, account, positions):
        p=self.p
        if self.emergency_stop: return self._refuse("EMERGENCY_STOP")
        if account.get("equity") is None or account.get("balance") is None: return self._refuse("ACCOUNT_STATE_MISSING")
        if p.get("max_daily_loss_pct") is None or p.get("max_total_loss_pct") is None: return self._refuse("LIMITS_UNKNOWN_SAFE_REFUSAL")
        initial=account["initial_capital"]
        if account["equity"] <= account["day_start_balance"] - p["max_daily_loss_pct"]/100*initial: return self._refuse("DAILY_LOSS_LIMIT_REACHED")
        if account["equity"] <= initial*(1-p["max_total_loss_pct"]/100): return self._refuse("MAX_LOSS_LIMIT_REACHED")
        if proposal.get("risk_pct") is None: return self._refuse("RISK_NOT_QUANTIFIED")
        if proposal["risk_pct"] > p.get("max_risk_per_position_pct", 0): return self._refuse("POSITION_RISK_EXCEEDS_LIMIT")
        same_dir=sum(1 for x in positions if x.get("direction")==proposal.get("direction"))
        if len(positions) >= p.get("max_simultaneous_positions", 0): return self._refuse("MAX_SIMULTANEOUS_POSITIONS")
        if same_dir >= p.get("max_same_direction", 0): return self._refuse("DIRECTIONAL_EXPOSURE_LIMIT")
        return {"decision":"APPROVED_BY_RISK_MANAGER","rule":"ALL_CHECKS_PASSED"}
    def _refuse(self, rule): return {"decision":"REFUSED","rule":rule}
    def trigger_emergency_stop(self): self.emergency_stop=True
    def reset_emergency_stop(self, authorised=False):
        if not authorised: raise PermissionError("reset reserve a une decision gouvernee")
        self.emergency_stop=False
