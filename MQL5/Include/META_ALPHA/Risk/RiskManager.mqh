// Risk Manager independant - autorite absolue de refus. Gemini ne peut ni le modifier ni le contourner.
// Profil FTMO 2-Step verifie sur ftmo.com le 2026-12-07: cible 10%/5%, perte jour 5% (seuil =
// balance 00:00 CE(S)T - 5% du capital initial, equity testee), perte max 10% statique, min 4 Trading Days.
#ifndef META_ALPHA_RISK_MQH
#define META_ALPHA_RISK_MQH
#include <META_ALPHA\Core\Types.mqh>

// Conversion UTC -> CE(S)T (regle europeenne: CEST de fin mars a fin octobre).
int MA_CetOffsetHours(datetime utc) {
   MqlDateTime s; TimeToStruct(utc, s);
   MqlDateTime mar; mar.year = s.year; mar.mon = 3; mar.day = 31; mar.hour = 1; mar.min = 0; mar.sec = 0; mar.day_of_week = 0; mar.day_of_year = 0;
   datetime mar31 = StructToTime(mar);
   while(true) { MqlDateTime c; TimeToStruct(mar31, c); if(c.day_of_week == 0) break; mar31 -= 86400; }
   MqlDateTime oct; oct.year = s.year; oct.mon = 10; oct.day = 31; oct.hour = 1; oct.min = 0; oct.sec = 0; oct.day_of_week = 0; oct.day_of_year = 0;
   datetime oct31 = StructToTime(oct);
   while(true) { MqlDateTime c; TimeToStruct(oct31, c); if(c.day_of_week == 0) break; oct31 -= 86400; }
   // CEST: dernier dimanche de mars 01:00 UTC -> dernier dimanche d'octobre 01:00 UTC
   return (utc >= mar31 && utc < oct31) ? 2 : 1;
}
datetime MA_UtcToCet(datetime utc) { return utc + MA_CetOffsetHours(utc) * 3600; }
datetime MA_CetMidnightUtc(datetime utcNow) {
   datetime cet = MA_UtcToCet(utcNow);
   MqlDateTime s; TimeToStruct(cet, s); s.hour = 0; s.min = 0; s.sec = 0;
   datetime cetMidnightAsUtcClock = StructToTime(s);
   // Reconvertir: on retire l'offset applicable a cet instant approxime
   return cetMidnightAsUtcClock - MA_CetOffsetHours(cetMidnightAsUtcClock) * 3600;
}

struct MA_RiskLimits {
   double riskPerTradePct;      // 0.25
   double dailyLossInternalPct; // 1.0
   double weeklyLossInternalPct;// 2.0
   double maxDrawdownInternalPct;// 4.0
   double providerDailyLossPct; // 5.0 (FTMO 2-Step)
   double providerMaxLossPct;   // 10.0 statique (FTMO 2-Step)
   int maxPositions;            // 1
   int maxEntriesPerDay;        // 1
   int maxConsecutiveLosses;    // 2 -> verrouillage journalier
   void LoadFTMO2StepDefaults() {
      riskPerTradePct = 0.25; dailyLossInternalPct = 1.0; weeklyLossInternalPct = 2.0;
      maxDrawdownInternalPct = 4.0; providerDailyLossPct = 5.0; providerMaxLossPct = 10.0;
      maxPositions = 1; maxEntriesPerDay = 1; maxConsecutiveLosses = 2;
   }
};

class MA_RiskManager {
   MA_RiskLimits lim;
   string m_prefix;
   double m_dayStartBalance; datetime m_dayKey;
   int m_entriesToday, m_consecutiveLosses;
   bool m_manualLock, m_dailyLock, m_weeklyLock;
   double m_weekStartEquity;
public:
   void Init(const string prefix) {
      lim.LoadFTMO2StepDefaults(); m_prefix = prefix;
      m_dayStartBalance = GlobalVariableGet(m_prefix + "_DayBalance");
      m_dayKey = (datetime)GlobalVariableGet(m_prefix + "_DayKey");
      m_entriesToday = (int)GlobalVariableGet(m_prefix + "_EntriesToday");
      m_consecutiveLosses = (int)GlobalVariableGet(m_prefix + "_ConsecLosses");
      m_manualLock = GlobalVariableGet(m_prefix + "_ManualLock") > 0.5;
      m_dailyLock = GlobalVariableGet(m_prefix + "_DailyLock") > 0.5;
      m_weeklyLock = GlobalVariableGet(m_prefix + "_WeeklyLock") > 0.5;
      m_weekStartEquity = GlobalVariableGet(m_prefix + "_WeekEquity");
      if(m_weekStartEquity <= 0) m_weekStartEquity = AccountInfoDouble(ACCOUNT_EQUITY);
   }
   void Persist() {
      GlobalVariableSet(m_prefix + "_DayBalance", m_dayStartBalance);
      GlobalVariableSet(m_prefix + "_DayKey", (double)m_dayKey);
      GlobalVariableSet(m_prefix + "_EntriesToday", m_entriesToday);
      GlobalVariableSet(m_prefix + "_ConsecLosses", m_consecutiveLosses);
      GlobalVariableSet(m_prefix + "_ManualLock", m_manualLock ? 1 : 0);
      GlobalVariableSet(m_prefix + "_DailyLock", m_dailyLock ? 1 : 0);
      GlobalVariableSet(m_prefix + "_WeeklyLock", m_weeklyLock ? 1 : 0);
      GlobalVariableSet(m_prefix + "_WeekEquity", m_weekStartEquity);
   }
   // A appeler regulierement: gere le changement de jour CE(S)T (reference = balance a minuit CE(S)T).
   void OnNewTickChecks(const MA_AccountEnv &acct) {
      datetime midnightUtc = MA_CetMidnightUtc(TimeGMT());
      if(m_dayKey != midnightUtc) {
         m_dayKey = midnightUtc; m_dayStartBalance = acct.balance; m_entriesToday = 0; m_dailyLock = false;
         MqlDateTime s; TimeToStruct(MA_UtcToCet(TimeGMT()), s);
         if(s.day_of_week == 1) { m_weeklyLock = false; m_weekStartEquity = acct.equity; }
         Persist();
      }
   }
   double ProviderDailyLimit(const MA_AccountEnv &acct) { return m_dayStartBalance - lim.providerDailyLossPct / 100.0 * acct.initialCapital; }
   double InternalDailyLimit(const MA_AccountEnv &acct) { return m_dayStartBalance - lim.dailyLossInternalPct / 100.0 * acct.initialCapital; }
   double ProviderMaxLimit(const MA_AccountEnv &acct) { return acct.initialCapital * (1.0 - lim.providerMaxLossPct / 100.0); }
   double RiskCash(const MA_AccountEnv &acct) {
      double base = MathMin(acct.initialCapital, acct.equity);
      return base * lim.riskPerTradePct / 100.0;
   }
   MA_RiskState State(const MA_AccountEnv &acct) {
      if(m_manualLock) return MANUAL_LOCK;
      if(acct.initialCapital <= 0) return PROVIDER_LIMIT_LOCK;
      if(acct.equity <= ProviderMaxLimit(acct)) return PROVIDER_LIMIT_LOCK;
      if(acct.equity <= ProviderDailyLimit(acct)) return DAILY_LOCK;
      if(m_dailyLock || acct.equity <= InternalDailyLimit(acct)) return DAILY_LOCK;
      if(m_weeklyLock || acct.equity <= m_weekStartEquity - lim.weeklyLossInternalPct / 100.0 * acct.initialCapital) return WEEKLY_LOCK;
      double ddLimit = acct.initialCapital * (1.0 - lim.maxDrawdownInternalPct / 100.0);
      if(acct.equity <= ddLimit) return MAX_DRAWDOWN_LOCK;
      if(acct.equity <= InternalDailyLimit(acct) + 0.005 * acct.initialCapital) return DAILY_LIMIT_APPROACHING;
      return RISK_CLEAR;
   }
   // Decision finale: retourne true uniquement si TOUT est conforme. Gemini ne passe jamais ici avant d'etre appele,
   // et son approbation ne remplace jamais cette verification (appelee apres Gemini, juste avant OrderCheck).
   bool Approve(const MA_AccountEnv &acct, const MA_Proposal &p, int openMaPositions, string &reason) {
      if(acct.initialCapital <= 0 || !acct.initialCapitalConfirmed) { reason = "Capital initial non etabli/confirme"; return false; }
      MA_RiskState st = State(acct);
      if(st != RISK_CLEAR && st != RISK_WARNING && st != DAILY_LIMIT_APPROACHING) { reason = "Etat de risque bloquant"; return false; }
      if(openMaPositions >= lim.maxPositions) { reason = "Position META ALPHA deja ouverte (max 1)"; return false; }
      if(m_entriesToday >= lim.maxEntriesPerDay) { reason = "Entree quotidienne deja utilisee (max 1/jour CE(S)T)"; return false; }
      if(m_consecutiveLosses >= lim.maxConsecutiveLosses) { reason = "Deux pertes consecutives: verrouillage, controle requis"; return false; }
      if(p.riskCash > RiskCash(acct) + 0.01) { reason = "Risque de la proposition superieur au risque autorise"; return false; }
      reason = "Conforme aux limites internes et FTMO 2-Step";
      return true;
   }
   void RegisterEntry() { m_entriesToday++; Persist(); }
   void RegisterDealResult(double profit) {
      if(profit < 0) m_consecutiveLosses++; else if(profit > 0) m_consecutiveLosses = 0;
      if(m_consecutiveLosses >= lim.maxConsecutiveLosses) m_dailyLock = true;
      Persist();
   }
   void SetManualLock(bool v) { m_manualLock = v; Persist(); }
   bool ManualLock() { return m_manualLock; }
   MA_RiskLimits Limits() { return lim; }
   int EntriesToday() { return m_entriesToday; }
};
#endif
