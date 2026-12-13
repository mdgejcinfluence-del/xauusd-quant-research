// Detection du compte, du capital initial et du symbole. Une donnee inconnue desarme le robot.
#ifndef META_ALPHA_ACCOUNT_MQH
#define META_ALPHA_ACCOUNT_MQH
#include <META_ALPHA\Core\Types.mqh>
#include <META_ALPHA\Core\Logger.mqh>

class MA_AccountDetector {
public:
   static bool Read(MA_AccountEnv &env) {
      env.broker = AccountInfoString(ACCOUNT_COMPANY);
      env.server = AccountInfoString(ACCOUNT_SERVER);
      env.currency = AccountInfoString(ACCOUNT_CURRENCY);
      env.balance = AccountInfoDouble(ACCOUNT_BALANCE);
      env.equity = AccountInfoDouble(ACCOUNT_EQUITY);
      env.marginFree = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
      env.leverage = AccountInfoInteger(ACCOUNT_LEVERAGE);
      env.tradeAllowed = (AccountInfoInteger(ACCOUNT_TRADE_ALLOWED) != 0 && MQLInfoInteger(MQL_TRADE_ALLOWED) != 0);
      long mode = AccountInfoInteger(ACCOUNT_TRADE_MODE);
      env.accountMode = (mode == ACCOUNT_TRADE_MODE_DEMO ? "DEMO" : (mode == ACCOUNT_TRADE_MODE_REAL ? "REAL" : "CONTEST"));
      return true;
   }
   // Recherche du capital initial dans l'historique des transactions (depots). Retourne 0 si incertain.
   static double DetectInitialCapitalFromHistory() {
      if(!HistorySelect(0, TimeCurrent())) return 0.0;
      double totalDeposits = 0.0; int depositCount = 0;
      int total = HistoryDealsTotal();
      for(int i = 0; i < total; i++) {
         ulong ticket = HistoryDealGetTicket(i);
         if(ticket == 0) continue;
         if(HistoryDealGetInteger(ticket, DEAL_ENTRY) != DEAL_ENTRY_IN) continue;
         long type = HistoryDealGetInteger(ticket, DEAL_TYPE);
         if(type == DEAL_TYPE_BALANCE) { totalDeposits += HistoryDealGetDouble(ticket, DEAL_PROFIT); depositCount++; }
      }
      if(depositCount == 1 && totalDeposits > 0) return totalDeposits;
      return 0.0; // plusieurs depots ou aucun: incertain -> confirmation demandee, robot desarme
   }
   static bool IsDemo(const MA_AccountEnv &env) { return env.accountMode == "DEMO"; }
};

class MA_SymbolAdapter {
public:
   static bool Read(const string symbol, MA_SymbolEnv &s) {
      s.symbol = symbol;
      s.contractSize = SymbolInfoDouble(symbol, SYMBOL_TRADE_CONTRACT_SIZE);
      s.tickSize = SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_SIZE);
      s.tickValue = SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE);
      s.point = SymbolInfoDouble(symbol, SYMBOL_POINT);
      s.volMin = SymbolInfoDouble(symbol, SYMBOL_VOLUME_MIN);
      s.volMax = SymbolInfoDouble(symbol, SYMBOL_VOLUME_MAX);
      s.volStep = SymbolInfoDouble(symbol, SYMBOL_VOLUME_STEP);
      s.stopsLevel = SymbolInfoInteger(symbol, SYMBOL_TRADE_STOPS_LEVEL);
      s.freezeLevel = SymbolInfoInteger(symbol, SYMBOL_TRADE_FREEZE_LEVEL);
      s.spreadPoints = (double)SymbolInfoInteger(symbol, SYMBOL_SPREAD);
      s.swapMode = SymbolInfoInteger(symbol, SYMBOL_SWAP_MODE);
      s.swapLong = SymbolInfoDouble(symbol, SYMBOL_SWAP_LONG);
      s.swapShort = SymbolInfoDouble(symbol, SYMBOL_SWAP_SHORT);
      string base = SymbolInfoString(symbol, SYMBOL_CURRENCY_BASE);
      string profit = SymbolInfoString(symbol, SYMBOL_CURRENCY_PROFIT);
      string descr = SymbolInfoString(symbol, SYMBOL_DESCRIPTION);
      StringToUpper(base); StringToUpper(descr);
      bool goldName = (StringFind(base, "XAU") >= 0 || StringFind(descr, "GOLD") >= 0 || StringFind(descr, "OR ") >= 0);
      s.isGoldUsd = (goldName && profit == "USD");
      return s.point > 0 && s.tickSize > 0 && s.volStep > 0;
   }
};
#endif
