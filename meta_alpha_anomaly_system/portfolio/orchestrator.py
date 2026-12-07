"""Orchestrateur de portefeuille en MODE OBSERVATION: signaux -> coordination -> Risk Manager -> journal.
Aucune execution n'existe dans ce module (pas de connecteur de trading importe)."""
from meta_alpha_anomaly_system.coordination.gemini_adapter import validate_engine_report
class ObservationOrchestrator:
    def __init__(self, coordinator, risk_manager):
        self.coordinator=coordinator; self.risk=risk_manager; self.journal=[]
    def step(self, engine_reports, account, positions):
        for r in engine_reports: validate_engine_report(r)
        coord=self.coordinator.coordinate(engine_reports, "OK" if account.get("equity") is not None else "UNKNOWN")
        entry={"reports":[r["engine_id"] for r in engine_reports],"coordination":coord,"risk_decisions":[]}
        if coord["decision"]=="FORWARD_TO_RISK_MANAGER":
            for r in engine_reports:
                if r.get("action")=="SIGNAL":
                    entry["risk_decisions"].append({"engine_id":r["engine_id"],
                        **self.risk.check_proposal({"direction":r["direction"],"risk_pct":r.get("risk_pct")}, account, positions)})
        self.journal.append(entry); return entry
def co_signal_matrix(journal_reports_by_engine):
    """Redondance: part des pas ou deux moteurs signalent en meme temps (meme direction)."""
    engines=list(journal_reports_by_engine)
    out={}
    for i,a in enumerate(engines):
        for b in engines[i+1:]:
            both=sum(1 for x,y in zip(journal_reports_by_engine[a], journal_reports_by_engine[b]) if x and y)
            n=max(1,len(journal_reports_by_engine[a]))
            out[f"{a}|{b}"]=round(both/n,3)
    return out
