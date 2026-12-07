"""Coordination des moteurs. Gemini = coordinateur borne, jamais decideur souverain.
Sans cle API configuree, le systeme fonctionne en mode securise (abstention coordonnee) ou en
coordinateur deterministe de test. Aucun appel payant ne peut etre declenche par ce module:
l'adaptateur reel exige une cle explicitement fournie et un budget d'appels borne; a defaut, repli securise."""
import os
class SafeModeCoordinator:
    name="SAFE_MODE"
    def coordinate(self, reports, risk_state):
        return {"decision":"ABSTAIN","reason":"coordinateur indisponible: mode securise","by":self.name}
class DeterministicCoordinator:
    """Coordinateur de reference (tests et mode degrade deterministe): ne fait que trier, detecter les conflits, transmettre."""
    name="DETERMINISTIC"
    def coordinate(self, reports, risk_state):
        longs=[r for r in reports if r.get("direction")=="LONG"]; shorts=[r for r in reports if r.get("direction")=="SHORT"]
        if longs and shorts: return {"decision":"ABSTAIN","reason":"conflit directionnel entre moteurs","by":self.name}
        if risk_state!="OK": return {"decision":"ABSTAIN","reason":f"etat risque={risk_state}","by":self.name}
        active=[r for r in reports if r.get("action")=="SIGNAL"]
        if not active: return {"decision":"ABSTAIN","reason":"aucun signal moteur","by":self.name}
        return {"decision":"FORWARD_TO_RISK_MANAGER","candidates":[r["engine_id"] for r in active],
                "reason":"aucun conflit; le Risk Manager decide seul de l'autorisation","by":self.name}
class GeminiCoordinator:
    """Adaptateur Gemini (niveau gratuit uniquement). Sans GEMINI_API_KEY: repli securise automatique."""
    name="GEMINI"
    def __init__(self, max_calls_per_day=50):
        self.key=os.environ.get("GEMINI_API_KEY"); self.max_calls=max_calls_per_day; self.calls_today=0
        self.fallback=SafeModeCoordinator()
    def coordinate(self, reports, risk_state):
        if not self.key: return self.fallback.coordinate(reports, risk_state) | {"note":"GEMINI_API_KEY absente: repli securise"}
        if self.calls_today>=self.max_calls: return self.fallback.coordinate(reports, risk_state) | {"note":"budget d'appels gratuit epuise: repli securise"}
        # Point d'integration reel (API gratuite) a brancher lors de la phase d'execution autorisee.
        return {"decision":"ABSTAIN","reason":"adaptateur non branche dans ce mandat (aucune facturation autorisee)","by":self.name}
def validate_engine_report(r):
    required={"engine_id","anomaly_id","action","direction","conditions","evidence"}
    missing=required-set(r)
    if missing: raise ValueError(f"rapport moteur incomplet: {missing}")
    if r["action"] not in ("SIGNAL","ABSTAIN"): raise ValueError("action invalide")
    return True
