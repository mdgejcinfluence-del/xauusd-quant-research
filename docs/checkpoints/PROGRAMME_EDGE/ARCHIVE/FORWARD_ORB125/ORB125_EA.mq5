// ORB125_EA.mq5 - ORB-125 figee (SPEC_ORB_125.json) pour forward DEMO uniquement.
// Aucun parametre de strategie reglable: range 9h30-9h59 ET, entree 1ere cloture M1
// apres 10h00 au-dela du range, stop cote oppose, sortie stop ou 15h59 ET, 1 trade/jour.
// Seuls reglages d'execution: symbole, risque % (defaut 0,5), magic.
#property strict
#include <Trade/Trade.mqh>
CTrade trade;
input string Symbole = "";              // vide = symbole du graphique
input double RisquePct = 0.5;           // % du solde risque si le stop est touche
input long   Magic = 125001;
string S;
datetime jourET = 0;
double rHi = 0, rLo = 0; bool rangePret = false, tradeDuJour = false, saute = false;

// --- conversion heure serveur -> New York (DST US code en dur) ---
int DimancheNumero(datetime t, int numero){ MqlDateTime dt; TimeToStruct(t, dt); dt.day = 1; dt.hour = 0; dt.min = 0; dt.sec = 0; datetime premier = StructToTime(dt); MqlDateTime p; TimeToStruct(premier, p); int decal = (7 - p.day_of_week) % 7; return 1 + decal + (numero - 1) * 7; }
datetime DebutDST(int an){ MqlDateTime d; ZeroMemory(d); d.year = an; d.mon = 3; d.day = DimancheNumero(TimeGMT(), 2); /* corrige ci-dessous */ return 0; }
long OffsetET(datetime tGMT){
   MqlDateTime g; TimeToStruct(tGMT, g);
   MqlDateTime d; ZeroMemory(d); d.year = g.year; d.mon = 3; d.day = 8; d.hour = 7;
   // 2e dimanche de mars: avancer jusqu'au dimanche
   datetime base = StructToTime(d); MqlDateTime b; TimeToStruct(base, b);
   int add = (7 - b.day_of_week) % 7; datetime debut = base + add * 86400;
   d.mon = 11; d.day = 1; d.hour = 6; base = StructToTime(d); TimeToStruct(base, b);
   add = (7 - b.day_of_week) % 7; datetime fin = base + add * 86400;
   return (tGMT >= debut && tGMT < fin) ? -4 * 3600 : -5 * 3600;
}
datetime VersET(datetime serveur){
   long decalServeur = (long)(serveur - TimeGMT());
   datetime gmt = serveur - decalServeur;
   return gmt + OffsetET(gmt);
}
int MinuteET(datetime serveur){ MqlDateTime e; TimeToStruct(VersET(serveur), e); return e.hour * 60 + e.min; }
datetime JourET(datetime serveur){ MqlDateTime e; TimeToStruct(VersET(serveur), e); e.hour = 0; e.min = 0; e.sec = 0; return StructToTime(e); }

bool PositionOuverte(){
   for(int i = PositionsTotal() - 1; i >= 0; i--){
      ulong tk = PositionGetTicket(i);
      if(tk && PositionGetString(POSITION_SYMBOL) == S && PositionGetInteger(POSITION_MAGIC) == Magic) return true;
   }
   return false;
}
void Journal(string msg){
   int h = FileOpen("ORB125_forward.csv", FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h != INVALID_HANDLE){ FileSeek(h, 0, SEEK_END); FileWrite(h, TimeToString(TimeTradeServer()), msg); FileClose(h); }
}
int OnInit(){ S = (Symbole == "" ? _Symbol : Symbole); trade.SetExpertMagicNumber(Magic); Journal("INIT " + S); return INIT_SUCCEEDED; }

void OnTick(){
   MqlRates bar[3];
   if(CopyRates(S, PERIOD_M1, 0, 3, bar) < 3) return;
   ArraySetAsSeries(bar, true);
   datetime j = JourET(bar[0].time);
   if(j != jourET){ jourET = j; rangePret = false; tradeDuJour = false; saute = false; rHi = 0; rLo = 0; }
   // construire le range avec les barres M1 terminees entre 9h30 et 9h59 ET
   MqlRates journee[700];
   int n = CopyRates(S, PERIOD_M1, 0, 700, journee);
   if(n <= 0) return;
   ArraySetAsSeries(journee, true);
   double hi = 0, lo = 1e18; int nb = 0; double ouv = 0;
   for(int i = n - 1; i >= 0; i--){
      if(JourET(journee[i].time) != jourET) continue;
      int m = MinuteET(journee[i].time);
      if(m >= 570 && m < 600){ if(nb == 0) ouv = journee[i].open; hi = MathMax(hi, journee[i].high); lo = MathMin(lo, journee[i].low); nb++; }
   }
   if(nb >= 25 && !rangePret && MinuteET(bar[0].time) >= 600){
      rHi = hi; rLo = lo; rangePret = true;
      if(ouv > 0 && (rHi - rLo) / ouv > 0.015){ saute = true; Journal("JOUR SAUTE range>1,5%"); }
   }
   if(saute) return;
   int mNow = MinuteET(bar[0].time);
   // sortie temps 15h59 ET
   if(PositionOuverte() && mNow >= 959){
      for(int i = PositionsTotal() - 1; i >= 0; i--){ ulong tk = PositionGetTicket(i); if(tk && PositionGetString(POSITION_SYMBOL) == S && PositionGetInteger(POSITION_MAGIC) == Magic) trade.PositionClose(tk); }
      Journal("SORTIE 15h59"); return;
   }
   if(tradeDuJour || PositionOuverte() || !rangePret) return;
   // entree: derniere barre M1 terminee (bar[1]) apres 10h00
   if(MinuteET(bar[1].time) < 600) return;
   double cl = bar[1].close;
   int sens = 0; double stop = 0;
   if(cl > rHi){ sens = 1; stop = rLo; } else if(cl < rLo){ sens = -1; stop = rHi; } else return;
   double prix = (sens == 1 ? SymbolInfoDouble(S, SYMBOL_ASK) : SymbolInfoDouble(S, SYMBOL_BID));
   double dist = MathAbs(prix - stop);
   if(dist <= 0) return;
   double solde = AccountInfoDouble(ACCOUNT_BALANCE);
   double valeurTick = SymbolInfoDouble(S, SYMBOL_TRADE_TICK_VALUE), tailleTick = SymbolInfoDouble(S, SYMBOL_TRADE_TICK_SIZE);
   if(valeurTick <= 0 || tailleTick <= 0) return;
   double perteParLot = dist / tailleTick * valeurTick;
   double lots = (solde * RisquePct / 100.0) / perteParLot;
   double lmin = SymbolInfoDouble(S, SYMBOL_VOLUME_MIN), lmax = SymbolInfoDouble(S, SYMBOL_VOLUME_MAX), lpas = SymbolInfoDouble(S, SYMBOL_VOLUME_STEP);
   lots = MathFloor(lots / lpas) * lpas;
   if(lots < lmin){ Journal("LOT TROP PETIT risque non atteignable"); tradeDuJour = true; return; }
   lots = MathMin(lots, lmax);
   bool ok = (sens == 1) ? trade.Buy(lots, S, prix, stop, 0, "ORB125") : trade.Sell(lots, S, prix, stop, 0, "ORB125");
   tradeDuJour = true;
   Journal((ok ? "ENTREE " : "ECHEC ENTREE ") + StringFormat("sens=%d prix=%.2f stop=%.2f lots=%.2f", sens, prix, stop, lots));
}
