// META ALPHA - Types et contrats entre modules. Aucun module ne contourne le Risk Manager.
#ifndef META_ALPHA_TYPES_MQH
#define META_ALPHA_TYPES_MQH

enum MA_Mode { MA_OBSERVATION=0, MA_DEMO_AUTO=1, MA_LIVE_LOCKED=2, MA_LIVE_ARMED=3 };
enum MA_TrendState { TS_BULLISH_STRONG, TS_BULLISH_VALID, TS_BEARISH_STRONG, TS_BEARISH_VALID, TS_RANGE, TS_TRANSITION, TS_CONFLICT, TS_UNKNOWN };
enum MA_VolState { VS_NORMAL, VS_CONTRACTION, VS_TRANSITION, VS_EXPANSION, VS_EXPANSION_MATURE, VS_DECAY, VS_UNKNOWN };
enum MA_PullbackState { PB_HIGH_QUALITY, PB_ACCEPTABLE, PB_WEAK, PB_DESTRUCTIVE, PB_INVALID };
enum MA_MomentumState { MO_CONFIRMED, MO_WEAK, MO_EXHAUSTED, MO_CONFLICT, MO_UNKNOWN };
enum MA_RiskState { RISK_CLEAR, RISK_WARNING, DAILY_LIMIT_APPROACHING, DAILY_LOCK, WEEKLY_LOCK, MAX_DRAWDOWN_LOCK, PROVIDER_LIMIT_LOCK, MANUAL_LOCK, EMERGENCY_STOP };
enum MA_Phase { PHASE_CHALLENGE, PHASE_VERIFICATION, PHASE_FUNDED, PHASE_UNKNOWN };

struct MA_AccountEnv {
   string broker, server, currency, accountMode;
   double balance, equity, marginFree;
   long leverage;
   bool tradeAllowed;
   double initialCapital;     // 0 = inconnu -> robot desarme
   bool initialCapitalConfirmed;
};

struct MA_SymbolEnv {
   string symbol;
   bool isGoldUsd;            // confirme par devise de cotation USD et description/base contenant l'or
   double contractSize, tickSize, tickValue, point;
   double volMin, volMax, volStep;
   long stopsLevel, freezeLevel;
   double spreadPoints;
   long swapMode; double swapLong, swapShort;
};

struct MA_GateResult {
   bool passed;
   string state;
   string reason;             // toujours renseigné: un refus doit etre explicable
   double value;
};

struct MA_Proposal {
   string id;
   string symbol;
   int direction;             // +1 BUY, -1 SELL
   double entry, stopLoss, takeProfit;
   double riskCash, riskPercent;
   double volume;             // calcule par le CostEngine/Risk Manager, jamais par Gemini
   double estimatedCostCash;
   MA_GateResult trend, volatility, pullback, momentum, session, execution, danger;
   datetime createdUtc;
   bool allDeterministicPassed;
};

string MA_ModeName(MA_Mode m) {
   switch(m) { case MA_OBSERVATION: return "OBSERVATION"; case MA_DEMO_AUTO: return "DEMO_AUTO";
               case MA_LIVE_LOCKED: return "LIVE_LOCKED"; case MA_LIVE_ARMED: return "LIVE_ARMED"; }
   return "INCONNU";
}
#endif
