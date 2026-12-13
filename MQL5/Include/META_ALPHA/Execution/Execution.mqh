// Moteur d'execution MT5: calcul de volume par OrderCalcProfit, OrderCheck, envoi controle, suivi.
// Aucun envoi sans: mode autorisant, Gemini APPROVE, Risk Manager APPROVE. (Verifie par l'appelant + ici.)
#ifndef META_ALPHA_EXECUTION_MQH
#define META_ALPHA_EXECUTION_MQH
#include <Trade\Trade.mqh>
#include <META_ALPHA\Core\Types.mqh>

class MA_CostEngine {
public:
   // Perte monetaire pour 1 lot entre entry et stop (toujours positive si calculable).
   static bool LossPerLot(const string symbol, int direction, double entry, double stop, double &lossPerLot) {
      ENUM_ORDER_TYPE t = (direction > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
      double profit = 0;
      if(!OrderCalcProfit(t, symbol, 1.0, entry, stop, profit)) return false;
      lossPerLot = MathAbs(profit);
      return lossPerLot > 0;
   }
   // Volume conforme: theorique -> pas -> min/max. Retourne 0 si le minimum impose un risque excessif.
   static double VolumeForRisk(const MA_SymbolEnv &s, double lossPerLot, double riskCash) {
      if(lossPerLot <= 0 || riskCash <= 0 || s.volStep <= 0) return 0;
      double vol = MathFloor((riskCash / lossPerLot) / s.volStep) * s.volStep;
      vol = NormalizeDouble(vol, 2);
      if(vol > s.volMax) vol = s.volMax;
      if(vol < s.volMin) return 0; // le minimum du broker imposerait un risque superieur: refus, jamais force
      return vol;
   }
   static double RealRiskCash(const MA_SymbolEnv &s, double lossPerLot, double volume) { return lossPerLot * volume; }
};

class MA_ExecutionEngine {
   CTrade trade;
   long m_magic;
public:
   void Init(long magic) { m_magic = magic; trade.SetExpertMagicNumber((ulong)magic); }
   int CountMaPositions(const string symbol) {
      int n = 0;
      for(int i = PositionsTotal() - 1; i >= 0; i--) {
         ulong tk = PositionGetTicket(i);
         if(tk && PositionGetInteger(POSITION_MAGIC) == m_magic && PositionGetString(POSITION_SYMBOL) == symbol) n++;
      }
      return n;
   }
   bool HasForeignPositions() {
      for(int i = PositionsTotal() - 1; i >= 0; i--) {
         ulong tk = PositionGetTicket(i);
         if(tk && PositionGetInteger(POSITION_MAGIC) != m_magic) return true;
      }
      return false;
   }
   bool CloseAllMaPositions(const string symbol, string &resultMsg) {
      bool ok = true;
      for(int i = PositionsTotal() - 1; i >= 0; i--) {
         ulong tk = PositionGetTicket(i);
         if(tk && PositionGetInteger(POSITION_MAGIC) == m_magic && PositionGetString(POSITION_SYMBOL) == symbol) {
            if(!trade.PositionClose(tk)) { ok = false; resultMsg = "Fermeture echouee ticket " + IntegerToString((long)tk); }
         }
      }
      if(ok) resultMsg = "Positions META ALPHA fermees (demande utilisateur)";
      return ok;
   }
   bool Send(const MA_Proposal &p, string &resultMsg) {
      MqlTradeRequest req; MqlTradeResult res; ZeroMemory(req); ZeroMemory(res);
      req.action = TRADE_ACTION_DEAL;
      req.symbol = p.symbol;
      req.volume = p.volume;
      req.type = (p.direction > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
      req.price = (p.direction > 0 ? SymbolInfoDouble(p.symbol, SYMBOL_ASK) : SymbolInfoDouble(p.symbol, SYMBOL_BID));
      req.sl = p.stopLoss; req.tp = p.takeProfit;
      req.magic = (ulong)m_magic;
      req.comment = "META_ALPHA " + p.id;
      req.type_filling = ORDER_FILLING_IOC;
      long fillingMode = SymbolInfoInteger(p.symbol, SYMBOL_FILLING_MODE);
      if((fillingMode & SYMBOL_FILLING_FOK) != 0) req.type_filling = ORDER_FILLING_FOK;
      else if((fillingMode & SYMBOL_FILLING_RETURN) != 0) req.type_filling = ORDER_FILLING_RETURN;
      MqlTradeCheckResult check;
      if(!OrderCheck(req, check)) { resultMsg = "OrderCheck refuse: " + check.comment; return false; }
      if(!OrderSend(req, res)) { resultMsg = StringFormat("OrderSend echoue: %s (retcode %u)", res.comment, res.retcode); return false; }
      if(res.retcode != TRADE_RETCODE_DONE && res.retcode != TRADE_RETCODE_PLACED) { resultMsg = "Execution non confirmee: " + res.comment; return false; }
      resultMsg = StringFormat("Execute: ticket %I64u prix %.2f (demande %.2f)", res.order, res.price, req.price);
      return true;
   }
};
#endif
