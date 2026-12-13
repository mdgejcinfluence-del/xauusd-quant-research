// Porte Gemini: appelee UNIQUEMENT sur une proposition deterministe complete.
// Reponse stricte APPROVE / REJECT / INSUFFICIENT_INFORMATION en JSON; toute anomalie = refus.
// La cle n'est jamais journalisee. Sans reponse valide et positive: aucun ordre.
#ifndef META_ALPHA_GEMINI_MQH
#define META_ALPHA_GEMINI_MQH
#include <META_ALPHA\Core\Types.mqh>
#include <META_ALPHA\Core\Logger.mqh>

class MA_GeminiGate {
   string m_apiKey, m_model;
   int m_callsToday; datetime m_dayKey;
   int m_timeoutMs;
public:
   void Init(const string apiKey, const string model, int timeoutMs) {
      m_apiKey = apiKey; m_model = model; m_timeoutMs = timeoutMs; m_callsToday = 0; m_dayKey = 0;
   }
   int CallsToday() { return m_callsToday; }
   bool HasKey() { return StringLen(m_apiKey) > 10; }
   static string SystemPrompt() {
      return "Tu es le controleur de coherence des propositions META ALPHA. Tu ne dois jamais creer une opportunite de trading. "
             "Tu ne dois jamais remplacer une donnee absente par une supposition. Signale toute contradiction, anomalie, donnee manquante, "
             "mauvaise condition de marche ou incoherence de calcul. Tu ne peux approuver que la proposition fournie. Tu ne peux pas modifier "
             "son volume, sa direction, son stop loss ou son take profit. En cas de doute, reponds INSUFFICIENT_INFORMATION. "
             "En cas de contradiction, reponds REJECT. Tu ne peux jamais contourner le Risk Manager. "
             "Reponds UNIQUEMENT en JSON: {\"decision\":\"APPROVE|REJECT|INSUFFICIENT_INFORMATION\",\"checks\":[],\"inconsistencies\":[],\"reasons\":[]}";
   }
   string BuildDossier(const MA_Proposal &p) {
      return StringFormat("{\"proposal_id\":\"%s\",\"symbol\":\"%s\",\"direction\":\"%s\",\"entry\":%.2f,\"stop_loss\":%.2f,\"take_profit\":%.2f,"
         "\"risk_cash\":%.2f,\"volume\":%.2f,\"gates\":{\"trend\":\"%s\",\"volatility\":\"%s\",\"pullback\":\"%s\",\"momentum\":\"%s\","
         "\"session\":\"%s\",\"execution\":\"%s\",\"danger\":\"%s\"}}",
         p.id, p.symbol, (p.direction > 0 ? "BUY" : "SELL"), p.entry, p.stopLoss, p.takeProfit, p.riskCash, p.volume,
         MA_Logger::Escape(p.trend.reason), MA_Logger::Escape(p.volatility.reason), MA_Logger::Escape(p.pullback.reason),
         MA_Logger::Escape(p.momentum.reason), MA_Logger::Escape(p.session.reason), MA_Logger::Escape(p.execution.reason), MA_Logger::Escape(p.danger.reason));
   }
   // Extrait la decision d'une reponse JSON stricte. Retourne "" si illisible (= refus par l'appelant).
   static string ParseDecision(const string json) {
      if(StringFind(json, "\"decision\"") < 0) return "";
      if(StringFind(json, "\"APPROVE\"") >= 0 && StringFind(json, "\"decision\":\"APPROVE\"") >= 0) return "APPROVE";
      if(StringFind(json, "\"REJECT\"") >= 0) return "REJECT";
      if(StringFind(json, "INSUFFICIENT_INFORMATION") >= 0) return "INSUFFICIENT_INFORMATION";
      return "";
   }
   // Appel reel a l'API Gemini (generateContent). URL a autoriser dans MT5 (Outils > Options > Expert Advisors).
   string Review(const MA_Proposal &p, string &decisionOut) {
      decisionOut = "";
      if(!HasKey()) return "Cle Gemini absente: proposition refusee";
      datetime today = TimeGMT() / 86400;
      if(today != m_dayKey) { m_dayKey = today; m_callsToday = 0; }
      if(m_callsToday >= 5) return "Budget quotidien d'appels Gemini atteint: proposition refusee";
      string url = "https://generativelanguage.googleapis.com/v1beta/models/" + m_model + ":generateContent";
      string payload = "{\"system_instruction\":{\"parts\":[{\"text\":\"" + MA_Logger::Escape(SystemPrompt()) + "\"}]},"
                       "\"contents\":[{\"parts\":[{\"text\":\"" + MA_Logger::Escape(BuildDossier(p)) + "\"}]}],"
                       "\"generationConfig\":{\"temperature\":0,\"response_mime_type\":\"application/json\"}}";
      char post[], result[]; string headers = "Content-Type: application/json\r\nX-goog-api-key: " + m_apiKey + "\r\n";
      StringToCharArray(payload, post, 0, WHOLE_ARRAY, CP_UTF8);
      int res = WebRequest("POST", url, headers, m_timeoutMs, post, result, headers);
      m_callsToday++;
      if(res == -1) return StringFormat("WebRequest echoue (erreur %d): verifier l'autorisation de l'URL dans MT5", GetLastError());
      string text = CharArrayToString(result, 0, WHOLE_ARRAY, CP_UTF8);
      decisionOut = ParseDecision(text);
      if(decisionOut == "") return "Reponse Gemini illisible: proposition refusee";
      return "Decision Gemini: " + decisionOut;
   }
};
#endif
