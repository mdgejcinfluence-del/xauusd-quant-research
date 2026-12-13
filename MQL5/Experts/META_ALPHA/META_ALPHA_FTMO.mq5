//+------------------------------------------------------------------+
//| META ALPHA - Selective Trend Expansion (FTMO 2-Step)              |
//| Robot deterministe selectif. Gemini = controle ponctuel.          |
//| Risk Manager = autorite absolue. Mode par defaut: OBSERVATION.    |
//| Aucun avantage statistique n'est garanti ni affirme.              |
//+------------------------------------------------------------------+
#property copyright "META ALPHA"
#property version   "1.00"
#property strict

// Custom headers live under MQL5/Include/META_ALPHA and use the terminal include search path.
#include <META_ALPHA\Core\Types.mqh>
#include <META_ALPHA\Core\Logger.mqh>
#include <META_ALPHA\Account\AccountEnv.mqh>
#include <META_ALPHA\Indicators\Engines.mqh>
#include <META_ALPHA\Risk\RiskManager.mqh>
#include <META_ALPHA\Gemini\GeminiGate.mqh>
#include <META_ALPHA\Execution\Execution.mqh>
#include <META_ALPHA\Dashboard\Dashboard.mqh>

// --- Entrees utilisateur (francais) ---
input MA_Mode InpMode = MA_OBSERVATION;                 // Mode de fonctionnement (OBSERVATION par defaut)
input string InpSymbolHint = "";                        // Symbole or (vide = symbole du graphique)
input double InpInitialCapitalManual = 0.0;             // Capital initial du challenge (0 = detection/confirmation requise)
input MA_Phase InpPhase = PHASE_UNKNOWN;                // Phase FTMO (CHALLENGE / VERIFICATION / FUNDED)
input string InpGeminiApiKey = "";                      // Cle API Gemini (jamais journalisee; preferez les Variables Globales)
input string InpGeminiModel = "gemini-2.5-flash";       // Modele Gemini (verifier qu'il accepte generateContent)
input int InpGeminiTimeoutMs = 8000;                    // Delai maximal d'appel Gemini (ms)
input int InpSessionStartUtc = 7;                       // Debut de session UTC (plage initiale, non validee)
input int InpSessionEndUtc = 17;                        // Fin de session UTC
input long InpMagic = 20261207;                         // Magic Number META ALPHA

MA_AccountEnv g_acct;
MA_SymbolEnv g_sym;
MA_TrendEngine g_trend;
MA_VolatilityEngine g_vol;
MA_PullbackEngine g_pullback;
MA_MomentumEngine g_momentum;
MA_SessionEngine g_session;
MA_DangerEngine g_danger;
MA_ExecutionEngine g_execQuality;
MA_ExecutionEngine g_exec;
MA_RiskManager g_risk;
MA_GeminiGate g_gemini;
MA_Dashboard g_dash;
datetime g_lastM5Bar = 0;
string g_symbol;
string g_status = "CONFIGURATION INCOMPLETE";
bool g_paused = false;

int OnInit() {
   g_symbol = (InpSymbolHint == "" ? Symbol() : InpSymbolHint);
   if(!SymbolSelect(g_symbol, true)) { MA_Logger::Info("INIT", "Symbole introuvable: " + g_symbol); return INIT_FAILED; }
   if(!MA_SymbolAdapter::Read(g_symbol, g_sym)) { MA_Logger::Info("INIT", "Proprietes du symbole illisibles"); return INIT_FAILED; }
   if(!g_sym.isGoldUsd) {
      MA_Logger::Info("INIT", "Symbole non confirme comme or/USD: trading refuse (" + g_symbol + ")");
      g_status = "CONFIGURATION INCOMPLETE - symbole non confirme comme XAUUSD";
   }
   MA_AccountDetector::Read(g_acct);
   double detected = MA_AccountDetector::DetectInitialCapitalFromHistory();
   g_acct.initialCapital = (InpInitialCapitalManual > 0 ? InpInitialCapitalManual : detected);
   g_acct.initialCapitalConfirmed = (InpInitialCapitalManual > 0);
   if(g_acct.initialCapital <= 0) MA_Logger::Info("INIT", "Capital initial incertain: robot desarme (renseigner InpInitialCapitalManual apres verification)");
   g_trend.Init(g_symbol); g_trend.Create();
   g_vol.Init(g_symbol); g_vol.Create();
   g_pullback.Init(g_symbol);
   g_momentum.Init(g_symbol); g_momentum.Create();
   g_session.Init(g_symbol); g_danger.Init(g_symbol); g_execQuality.Init(g_symbol);
   g_risk.Init("MA_" + IntegerToString(InpMagic));
   string key = InpGeminiApiKey;
   if(key == "" && GlobalVariableCheck("MA_GEMINI_KEY_SET")) {
      // La cle peut etre stockee chiffree par l'outil compagnon; ici on ne lit jamais de cle en clair depuis un fichier.
      MA_Logger::Info("INIT", "Cle Gemini: utiliser le champ de saisie de l'EA (non journalisee)");
   }
   g_gemini.Init(key, InpGeminiModel, InpGeminiTimeoutMs);
   g_exec.Init(InpMagic);
   g_dash.Init("MA_DASH_");
   EventSetTimer(5);
   MA_Logger::Info("INIT", "META ALPHA demarre en mode " + MA_ModeName(InpMode) + " sur " + g_symbol);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason) {
   g_trend.Release(); g_vol.Release(); g_momentum.Release();
   EventKillTimer();
}

bool IsNewClosedM5Bar() {
   datetime t = iTime(g_symbol, PERIOD_M5, 1);
   if(t != g_lastM5Bar && t > 0) { g_lastM5Bar = t; return true; }
   return false;
}

int CountTradingDays() {
   // Jours CE(S)T distincts avec au moins un deal d'ouverture du robot (objectif min 4 jours: suivi, jamais force).
   if(!HistorySelect(0, TimeCurrent())) return 0;
   string days[];
   int total = HistoryDealsTotal();
   for(int i = 0; i < total; i++) {
      ulong tk = HistoryDealGetTicket(i);
      if(!tk || HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagic) continue;
      if(HistoryDealGetInteger(tk, DEAL_ENTRY) != DEAL_ENTRY_IN) continue;
      datetime cet = MA_UtcToCet((datetime)HistoryDealGetInteger(tk, DEAL_TIME));
      string d = TimeToString(cet, TIME_DATE);
      bool found = false;
      for(int k = 0; k < ArraySize(days); k++) if(days[k] == d) found = true;
      if(!found) { int n = ArraySize(days); ArrayResize(days, n + 1); days[n] = d; }
   }
   return ArraySize(days);
}

// Construction sequentielle d'une proposition. Chaque porte obligatoire peut refuser: aucun score compensatoire.
bool BuildProposal(int direction, MA_Proposal &p, string &refusal) {
   ZeroMemory(p);
   p.direction = direction;
   p.symbol = g_symbol;
   p.id = StringFormat("MA-%I64d", (long)TimeGMT());
   p.createdUtc = TimeGMT();
   p.trend = g_trend.Evaluate(direction);
   if(!p.trend.passed) { refusal = "Tendance: " + p.trend.reason; return false; }
   p.volatility = g_vol.Evaluate();
   if(!p.volatility.passed) { refusal = "Volatilite: " + p.volatility.reason; return false; }
   double retracement, swingLevel;
   p.pullback = g_pullback.Evaluate(direction, g_vol.AtrM15(), retracement, swingLevel);
   if(!p.pullback.passed) { refusal = "Correction: " + p.pullback.reason; return false; }
   p.momentum = g_momentum.Evaluate(direction);
   if(!p.momentum.passed) { refusal = "Momentum: " + p.momentum.reason; return false; }
   p.session = g_session.Evaluate(InpSessionStartUtc, InpSessionEndUtc);
   if(!p.session.passed) { refusal = "Session: " + p.session.reason; return false; }
   bool calAvail; int minsNews = g_danger.MinutesToNextHighImpactUSD(calAvail);
   MqlTick tick; if(!SymbolInfoTick(g_symbol, tick)) { refusal = "Cotations indisponibles"; return false; }
   double spreadPts = (tick.ask - tick.bid) / g_sym.point;
   double atrM5Pts = g_vol.AtrM5() / g_sym.point;
   p.danger = g_danger.Evaluate(g_sym, spreadPts, atrM5Pts, calAvail, minsNews);
   if(!p.danger.passed) { refusal = "Danger: " + p.danger.reason; return false; }
   // Stop structurel M15 + tampon, plage 0,8 a 2,5 ATR M15
   double entry = (direction > 0 ? tick.ask : tick.bid);
   double atrM15 = g_vol.AtrM15();
   double buffer = MathMax(0.15 * atrM15, (tick.ask - tick.bid));
   double stop = (direction > 0) ? swingLevel - buffer : swingLevel + buffer;
   double dist = MathAbs(entry - stop);
   if(dist < 0.8 * atrM15 || dist > 2.5 * atrM15) { refusal = "Distance du stop hors plage 0,8-2,5 ATR M15"; return false; }
   p.entry = entry; p.stopLoss = stop;
   p.takeProfit = (direction > 0) ? entry + 2.0 * dist : entry - 2.0 * dist;
   // Volume et risque reels via OrderCalcProfit
   double lossPerLot;
   if(!MA_CostEngine::LossPerLot(g_symbol, direction, entry, stop, lossPerLot)) { refusal = "OrderCalcProfit indisponible"; return false; }
   p.riskPercent = g_risk.Limits().riskPerTradePct;
   p.riskCash = g_risk.RiskCash(g_acct);
   p.volume = MA_CostEngine::VolumeForRisk(g_sym, lossPerLot, p.riskCash);
   if(p.volume <= 0) { refusal = "Volume impossible sans depasser le risque (minimum broker trop eleve)"; return false; }
   p.riskCash = MA_CostEngine::RealRiskCash(g_sym, lossPerLot, p.volume);
   double spreadCostCash = lossPerLot * p.volume * (spreadPts > 0 ? ((tick.ask - tick.bid) / (dist > 0 ? dist : 1)) : 0);
   p.estimatedCostCash = MathAbs(spreadCostCash);
   p.execution = g_execQuality.Evaluate(spreadPts, atrM5Pts, p.estimatedCostCash, p.riskCash);
   if(!p.execution.passed) { refusal = "Execution: " + p.execution.reason; return false; }
   double netRatio = (2.0 * dist - (tick.ask - tick.bid)) / dist;
   if(netRatio < 1.8) { refusal = "Ratio net potentiel inferieur a 1,8 apres spread"; return false; }
   p.allDeterministicPassed = true;
   return true;
}

void Evaluate() {
   MA_AccountDetector::Read(g_acct);
   if(InpInitialCapitalManual > 0) { g_acct.initialCapital = InpInitialCapitalManual; g_acct.initialCapitalConfirmed = true; }
   MA_SymbolAdapter::Read(g_symbol, g_sym);
   g_risk.OnNewTickChecks(g_acct);
   string lines[];
   if(!g_sym.isGoldUsd) { g_status = "CONFIGURATION INCOMPLETE - symbole non confirme"; return; }
   if(g_acct.initialCapital <= 0) { g_status = "CONFIGURATION INCOMPLETE - capital initial inconnu"; return; }
   if(g_paused) { g_status = "EN VEILLE (pause utilisateur)"; return; }
   MA_RiskState rs = g_risk.State(g_acct);
   if(rs == DAILY_LOCK) { g_status = "ARRET JOURNALIER"; return; }
   if(rs == WEEKLY_LOCK) { g_status = "ARRET HEBDOMADAIRE"; return; }
   if(rs == MAX_DRAWDOWN_LOCK || rs == PROVIDER_LIMIT_LOCK || rs == MANUAL_LOCK || rs == EMERGENCY_STOP) { g_status = "ARRET DE SECURITE"; return; }
   if(g_exec.CountMaPositions(g_symbol) > 0) { g_status = "POSITION OUVERTE"; return; }
   if(g_exec.HasForeignPositions()) { g_status = "CONFIGURATION INCOMPLETE - positions etrangeres detectees"; return; }
   g_status = "ANALYSE DU MARCHE";
   for(int dir = 1; dir >= -1; dir -= 2) {
      MA_Proposal p; string refusal;
      if(!BuildProposal(dir, p, refusal)) {
         ArrayResize(lines, ArraySize(lines) + 1);
         lines[ArraySize(lines) - 1] = (dir > 0 ? "BUY refuse: " : "SELL refuse: ") + refusal;
         continue;
      }
      // Proposition deterministe complete.
      string geminiDecision = "", geminiMsg = "non appele (mode observation ou verrouillage)";
      bool geminiOk = false;
      bool mayExecute = (InpMode == MA_DEMO_AUTO && MA_AccountDetector::IsDemo(g_acct)) ||
                        (InpMode == MA_LIVE_ARMED && !MA_AccountDetector::IsDemo(g_acct));
      if(mayExecute) {
         geminiMsg = g_gemini.Review(p, geminiDecision);
         geminiOk = (geminiDecision == "APPROVE");
      }
      string riskReason;
      bool riskOk = false;
      if(geminiOk) riskOk = g_risk.Approve(g_acct, p, g_exec.CountMaPositions(g_symbol), riskReason);
      string execResult = "aucun ordre (mode/gemini/risque)";
      if(geminiOk && riskOk && mayExecute) {
         if(g_exec.Send(p, execResult)) g_risk.RegisterEntry();
      }
      MA_Logger::Proposal(MA_Logger::ProposalToJson(p, geminiMsg + "/" + geminiDecision, riskReason, execResult));
      g_status = geminiOk ? (riskOk ? "PRET A ENTRER / EXECUTION SELON MODE" : "RISQUE REFUSE") : "GEMINI A REFUSE OU INDISPONIBLE";
      ArrayResize(lines, ArraySize(lines) + 1);
      lines[ArraySize(lines) - 1] = StringFormat("%s: proposition complete (risque %.2f, volume %.2f) - %s", (dir > 0 ? "BUY" : "SELL"), p.riskCash, p.volume, execResult);
   }
   g_dash.Render(g_status, g_acct, g_sym, lines);
}

void OnTick() {
   if(IsNewClosedM5Bar()) Evaluate();
}

void OnTimer() {
   // Rafraichissement du tableau de bord et des verrouillages (jamais d'analyse sur bougie en formation).
   MA_AccountDetector::Read(g_acct);
   if(InpInitialCapitalManual > 0) { g_acct.initialCapital = InpInitialCapitalManual; g_acct.initialCapitalConfirmed = true; }
   g_risk.OnNewTickChecks(g_acct);
   string lines[]; ArrayResize(lines, 1);
   lines[0] = StringFormat("Jours de trading (robot): %d | Entrees aujourd'hui: %d | Appels Gemini: %d", CountTradingDays(), g_risk.EntriesToday(), g_gemini.CallsToday());
   g_dash.Render(g_status, g_acct, g_sym, lines);
}

void OnChartEvent(const int id, const long &lparam, const double &dparam, const string &sparam) {
   if(id != CHARTEVENT_OBJECT_CLICK) return;
   if(StringFind(sparam, "BtnPause") >= 0) { g_paused = true; g_status = "EN VEILLE (pause utilisateur)"; }
   if(StringFind(sparam, "BtnResume") >= 0) { g_paused = false; } // ne supprime aucun verrouillage de risque
   if(StringFind(sparam, "BtnStopEntries") >= 0) { g_risk.SetManualLock(true); }
   if(StringFind(sparam, "BtnClose") >= 0) {
      string msg; g_exec.CloseAllMaPositions(g_symbol, msg);
      MA_Logger::Info("DASHBOARD", msg);
   }
}
