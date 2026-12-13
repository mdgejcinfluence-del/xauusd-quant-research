// Tableau de bord en francais (objets graphiques). Les boutons de reprise ne suppriment jamais un verrouillage officiel.
#ifndef META_ALPHA_DASHBOARD_MQH
#define META_ALPHA_DASHBOARD_MQH
#include <META_ALPHA\Core\Types.mqh>
class MA_Dashboard {
   string m_prefix;
public:
   void Init(const string prefix) { m_prefix = prefix; }
   void Label(const string name, int x, int y, const string text, color clr = clrWhite) {
      string n = m_prefix + name;
      if(ObjectFind(0, n) < 0) { ObjectCreate(0, n, OBJ_LABEL, 0, 0, 0); ObjectSetInteger(0, n, OBJPROP_CORNER, CORNER_LEFT_UPPER); }
      ObjectSetInteger(0, n, OBJPROP_XDISTANCE, x); ObjectSetInteger(0, n, OBJPROP_YDISTANCE, y);
      ObjectSetString(0, n, OBJPROP_TEXT, text); ObjectSetInteger(0, n, OBJPROP_COLOR, clr);
      ObjectSetInteger(0, n, OBJPROP_FONTSIZE, 9);
   }
   void Button(const string name, int x, int y, const string text) {
      string n = m_prefix + name;
      if(ObjectFind(0, n) < 0) { ObjectCreate(0, n, OBJ_BUTTON, 0, 0, 0); ObjectSetInteger(0, n, OBJPROP_XSIZE, 150); ObjectSetInteger(0, n, OBJPROP_YSIZE, 22); }
      ObjectSetInteger(0, n, OBJPROP_XDISTANCE, x); ObjectSetInteger(0, n, OBJPROP_YDISTANCE, y);
      ObjectSetString(0, n, OBJPROP_TEXT, text);
   }
   void Render(const string status, const MA_AccountEnv &a, const MA_SymbolEnv &s, const string lines[]) {
      Label("Title", 10, 15, "META ALPHA - Selective Trend Expansion", clrGold);
      Label("Status", 10, 35, "Statut: " + status, clrYellow);
      Label("Account", 10, 55, StringFormat("Capital initial: %.2f | Balance: %.2f | Equity: %.2f %s", a.initialCapital, a.balance, a.equity, a.currency));
      Label("Broker", 10, 75, StringFormat("Serveur: %s | Symbole: %s | Spread: %.0f points", a.server, s.symbol, s.spreadPoints));
      for(int i = 0; i < ArraySize(lines) && i < 12; i++) Label("Gate" + IntegerToString(i), 10, 100 + i * 18, lines[i]);
      Button("BtnPause", 10, 330, "PAUSE");
      Button("BtnResume", 170, 330, "REPRENDRE");
      Button("BtnStopEntries", 330, 330, "ARRETER LES ENTREES");
      Button("BtnClose", 490, 330, "FERMER POSITION META ALPHA");
      ChartRedraw();
   }
};
#endif
