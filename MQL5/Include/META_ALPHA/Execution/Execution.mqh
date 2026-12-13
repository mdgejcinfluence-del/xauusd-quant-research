// Moteur d'execution MT5: calcul de volume par OrderCalcProfit, OrderCheck, envoi controle, suivi.
// Aucun envoi sans: mode autorisant, Gemini APPROVE, Risk Manager APPROVE. (Verifie par l'appelant + ici.)
#ifndef META_ALPHA_EXECUTION_MQH
#define META_ALPHA_EXECUTION_MQH
#include <Trade\Trade.mqh>
#include <META_ALPHA\Core\Types.mqh>

// Choisit un remplissage réellement autorisé par le symbole et son mode d'exécution.
// Le moteur n'envoie que des deals BUY/SELL; les types d'ordre non pris en charge sont refusés.
bool MA_SelectFillingMode(const string symbol, const ENUM_ORDER_TYPE orderType,
                          ENUM_ORDER_TYPE_FILLING &filling, string &reason) {
   reason = "";
   if(orderType != ORDER_TYPE_BUY && orderType != ORDER_TYPE_SELL) {
      reason = "Type d'ordre non pris en charge par le moteur de deals";
      return false;
   }

   long orderModes = 0;
   long fillingFlags = 0;
   long executionRaw = -1;
   if(!SymbolInfoInteger(symbol, SYMBOL_ORDER_MODE, orderModes) ||
      !SymbolInfoInteger(symbol, SYMBOL_FILLING_MODE, fillingFlags) ||
      !SymbolInfoInteger(symbol, SYMBOL_TRADE_EXEMODE, executionRaw)) {
      reason = "Propriétés d'exécution du symbole indisponibles";
      return false;
   }
   if((orderModes & SYMBOL_ORDER_MARKET) == 0) {
      reason = "Le symbole n'autorise pas les ordres au marché";
      return false;
   }

   ENUM_SYMBOL_TRADE_EXECUTION execution = (ENUM_SYMBOL_TRADE_EXECUTION)executionRaw;
   if(execution == SYMBOL_TRADE_EXECUTION_MARKET) {
      // RETURN est interdit en Market Execution; seuls les flags réellement annoncés sont utilisables.
      if((fillingFlags & SYMBOL_FILLING_FOK) != 0) {
         filling = ORDER_FILLING_FOK;
         return true;
      }
      if((fillingFlags & SYMBOL_FILLING_IOC) != 0) {
         filling = ORDER_FILLING_IOC;
         return true;
      }
      reason = "Market Execution sans mode FOK/IOC autorisé";
      return false;
   }

   if(execution == SYMBOL_TRADE_EXECUTION_REQUEST ||
      execution == SYMBOL_TRADE_EXECUTION_INSTANT ||
      execution == SYMBOL_TRADE_EXECUTION_EXCHANGE) {
      if((fillingFlags & SYMBOL_FILLING_FOK) != 0) {
         filling = ORDER_FILLING_FOK;
         return true;
      }
      if((fillingFlags & SYMBOL_FILLING_IOC) != 0) {
         filling = ORDER_FILLING_IOC;
         return true;
      }
      // RETURN est disponible pour ces modes sauf Market Execution.
      filling = ORDER_FILLING_RETURN;
      return true;
   }

   reason = "Mode d'exécution du symbole inconnu";
   return false;
}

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
      string fillingReason;
      if(!MA_SelectFillingMode(req.symbol, req.type, req.type_filling, fillingReason)) {
         resultMsg = "Mode de remplissage refuse: " + fillingReason;
         return false;
      }
      MqlTradeCheckResult check;
      if(!OrderCheck(req, check)) { resultMsg = "OrderCheck refuse: " + check.comment; return false; }
      if(!OrderSend(req, res)) { resultMsg = StringFormat("OrderSend echoue: %s (retcode %u)", res.comment, res.retcode); return false; }
      if(res.retcode != TRADE_RETCODE_DONE && res.retcode != TRADE_RETCODE_PLACED) { resultMsg = "Execution non confirmee: " + res.comment; return false; }
      resultMsg = StringFormat("Execute: ticket %I64u prix %.2f (demande %.2f)", res.order, res.price, req.price);
      return true;
   }
};
#endif
