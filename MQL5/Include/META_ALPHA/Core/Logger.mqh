// Journalisation structuree. Ne jamais appeler avec la cle Gemini ni le numero de compte complet.
#ifndef META_ALPHA_LOGGER_MQH
#define META_ALPHA_LOGGER_MQH
class MA_Logger {
public:
   static void Info(const string module, const string message) {
      PrintFormat("[META_ALPHA][%s] %s", module, message);
   }
   static void Proposal(const string jsonLine) {
      PrintFormat("[META_ALPHA][PROPOSAL] %s", jsonLine);
      int h = FileOpen("META_ALPHA\\proposals.jsonl", FILE_WRITE|FILE_READ|FILE_TXT|FILE_ANSI);
      if(h != INVALID_HANDLE) { FileSeek(h, 0, SEEK_END); FileWriteString(h, jsonLine + "\n"); FileClose(h); }
   }
   static string Escape(const string s) {
      string r = s; StringReplace(r, "\\", "\\\\"); StringReplace(r, "\"", "\\\""); StringReplace(r, "\n", " ");
      return r;
   }
   static string ProposalToJson(const MA_Proposal &p, const string gemini, const string risk, const string execResult) {
      return StringFormat("{\"id\":\"%s\",\"symbol\":\"%s\",\"direction\":%d,\"entry\":%.2f,\"sl\":%.2f,\"tp\":%.2f,"
         "\"risk_cash\":%.2f,\"volume\":%.2f,\"trend\":\"%s\",\"volatility\":\"%s\",\"pullback\":\"%s\",\"momentum\":\"%s\","
         "\"session\":\"%s\",\"execution\":\"%s\",\"danger\":\"%s\",\"gemini\":\"%s\",\"risk_manager\":\"%s\",\"execution\":\"%s\"}",
         p.id, p.symbol, p.direction, p.entry, p.stopLoss, p.takeProfit, p.riskCash, p.volume,
         Escape(p.trend.reason), Escape(p.volatility.reason), Escape(p.pullback.reason), Escape(p.momentum.reason),
         Escape(p.session.reason), Escape(p.execution.reason), Escape(p.danger.reason), gemini, risk, execResult);
   }
};
#endif
