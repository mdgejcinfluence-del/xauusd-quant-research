//+------------------------------------------------------------------+
//| ORB125_EA.mq5 - ORB-125 FIGEE (SPEC_ORB_125.json, SHA 1be26409)  |
//| Forward DEMO uniquement. Aucun parametre de strategie reglable.  |
//| Regle (inchangee): range 9h30-9h59 ET; jour saute si range >1,5%  |
//| de l'ouverture; entree a la cloture de la 1re barre M1 apres      |
//| 10h00 ET au-dela du range; stop cote oppose POSE CHEZ LE BROKER  |
//| des l'entree; aucune cible; sortie stop ou 15h59 ET; 1 trade/j.  |
//| Seuls reglages: EXECUTION (capital, risque <=1%, plafond de lot, |
//| decalage d'heure, tolerances declarees des garde-fous).          |
//+------------------------------------------------------------------+
#property strict
#property version "2.00"
#include <Trade/Trade.mqh>
CTrade trade;

//---------------- ENTREES (execution seulement) ---------------------
enum BaseCapital { BASE_COURANT, BASE_INITIALE_FIXE };
enum ModeHeure   { HEURE_AUTO_GMT, HEURE_MANUELLE };
input string        InpSymbole = "";                    // vide = symbole du graphique
input BaseCapital   InpBaseCapital = BASE_COURANT;      // defaut = convention du backtest (capital courant compose)
input double        InpRisquePct = 0.5;                 // % risque par trade (PLAFOND DUR code: 1.0)
input double        InpPlafondLot = 10.0;               // plafond de lot (apres arrondi au pas)
input long          InpMagic = 125001;                  // identifiant magique unique
input ModeHeure     InpModeHeure = HEURE_AUTO_GMT;      // conversion serveur -> New York
input int           InpCorrectionMinutes = 0;           // correction manuelle du decalage calcule (minutes, +/-)
input int           InpDecalageManuelHiverMin = 420;    // mode manuel: minutes a retrancher au serveur (heure d'hiver US)
input int           InpDecalageManuelEteMin = 420;      // mode manuel: minutes a retrancher au serveur (heure d'ete US)
input double        InpSeuilPerteJourPct = 2.0;         // garde-fou: perte journaliere (sous la pause firme de 3%)
input double        InpSeuilDDTotalPct = 4.0;           // garde-fou: DD depuis capital initial (sous les 6%)
input int           InpToleranceHeureMin = 15;          // tolerance DECLAREE de l'auto-controle d'heure (minutes)
input double        InpFacteurSautVolume = 4.0;         // saut de volume = volume >= facteur x mediane 8h00-9h29 ET
input double        InpSpreadAlerteBp = 4.0;            // alerte journalisee si spread > ce seuil (AUCUN filtre)
input double        InpCapitalInitialRef = 0.0;         // 0 = solde au 1er lancement (persistant); sinon reference imposee
input string        InpFichierJournal = "ORB125_forward.csv";

//---------------- CONSTANTES DE LA REGLE FIGEE ----------------------
#define MIN_RANGE_DEB 570        // 9h30 ET en minutes
#define MIN_RANGE_FIN 600        // 10h00 ET
#define MIN_SORTIE    959        // 15h59 ET
#define NB_BARRES_RANGE_MIN 25
#define LARGEUR_MAX_PCT 1.5      // jour saute si range > 1,5% de l'ouverture (spec figee)
#define RISQUE_PLAFOND_DUR 1.0   // % - refus au demarrage au-dela

string   S;
string   PREFIXE_GV;
bool     g_arretTotal = false;
bool     g_deconnecteSignale = false;
datetime g_derniereBarre = 0;
int      g_dernierJourTraite = 0;

//---------------- utilitaires temps --------------------------------
int DimancheDuMois(int an, int mois, int nieme){
   MqlDateTime d; ZeroMemory(d); d.year=an; d.mon=mois; d.day=1;
   datetime premier = StructToTime(d); MqlDateTime p; TimeToStruct(premier,p);
   int ajout = (7 - p.day_of_week) % 7;
   return 1 + ajout + (nieme-1)*7;
}
bool EstEteUS(datetime tGMT){ // 2e dim mars 07:00 UTC -> 1er dim nov 06:00 UTC
   MqlDateTime g; TimeToStruct(tGMT,g);
   MqlDateTime d; ZeroMemory(d); d.year=g.year; d.hour=7; d.mon=3;
   d.day=DimancheDuMois(g.year,3,2); datetime debut=StructToTime(d);
   d.mon=11; d.hour=6; d.day=DimancheDuMois(g.year,11,1); datetime fin=StructToTime(d);
   return (tGMT>=debut && tGMT<fin);
}
datetime VersNY(datetime serveur){
   if(InpModeHeure==HEURE_MANUELLE){
      bool ete = EstEteUS(serveur); // approximation: date serveur proche de la date GMT
      int dec = ete ? InpDecalageManuelEteMin : InpDecalageManuelHiverMin;
      return serveur - dec*60;
   }
   long decalageServeurGMT = (long)serveur - (long)TimeGMT();
   datetime gmt = (datetime)((long)serveur - decalageServeurGMT);
   datetime ny = gmt + (EstEteUS(gmt) ? -4*3600 : -5*3600);
   return ny + InpCorrectionMinutes*60;
}
int MinuteNY(datetime serveur){ MqlDateTime e; TimeToStruct(VersNY(serveur),e); return e.hour*60+e.min; }
int JourCle(datetime serveur){ MqlDateTime e; TimeToStruct(VersNY(serveur),e); return e.year*10000+e.mon*100+e.day; }
string HeureNYStr(datetime serveur){ return TimeToString(VersNY(serveur), TIME_DATE|TIME_SECONDS); }

//---------------- journal CSV ---------------------------------------
void Journal(string ligne){
   int h = FileOpen(InpFichierJournal, FILE_READ|FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON);
   if(h==INVALID_HANDLE){ Print("ORB125: journal inaccessible: ", ligne); return; }
   if(FileSize(h)==0)
      FileWriteString(h, "horodatage_serveur;evenement;heure_NY;symbole;sens;entree_theorique;entree_executee;slippage_bp;spread_entree_bp;spread_sortie_bp;swap;commission;lot;risque_pct_reel;risque_eur_reel;distance_stop_points;largeur_range_points;ecart_distance_vs_range_pct;resultat_R_backtest;resultat_R_distance;prix_sortie;motif_sortie;commentaire\r\n");
   FileSeek(h,0,SEEK_END);
   FileWriteString(h, TimeToString(TimeTradeServer(),TIME_DATE|TIME_SECONDS)+";"+ligne+"\r\n");
   FileClose(h);
}
void JournalEvenement(string ev, string commentaire){
   Journal(ev+";;;;;0;0;0;0;0;0;0;0;0;0;0;0;0;0;0;0;;"+commentaire);
}

//---------------- etat persistant (variables globales terminal) -----
string GV(string cle){ return PREFIXE_GV+cle; }
void GVSet(string cle, double v){ GlobalVariableSet(GV(cle), v); }
double GVGet(string cle, double defaut=0.0){ return GlobalVariableCheck(GV(cle)) ? GlobalVariableGet(GV(cle)) : defaut; }
double CapitalInitial(){
   if(InpCapitalInitialRef>0) return InpCapitalInitialRef;
   double ci = GVGet("CAPINIT",0.0);
   if(ci<=0){ ci = AccountInfoDouble(ACCOUNT_BALANCE); GVSet("CAPINIT",ci); }
   return ci;
}
double BaseDeCalcul(){
   if(InpBaseCapital==BASE_INITIALE_FIXE) return CapitalInitial();
   return AccountInfoDouble(ACCOUNT_BALANCE); // convention du backtest: capital courant
}

//---------------- position & fermeture -------------------------------
bool PositionOuverte(ulong &ticket){
   for(int i=PositionsTotal()-1;i>=0;i--){
      ticket = PositionGetTicket(i);
      if(ticket && PositionGetString(POSITION_SYMBOL)==S && PositionGetInteger(POSITION_MAGIC)==InpMagic) return true;
   }
   ticket=0; return false;
}
double SpreadBp(){
   double bid=SymbolInfoDouble(S,SYMBOL_BID), ask=SymbolInfoDouble(S,SYMBOL_ASK);
   if(bid<=0 || ask<=bid) return 0.0;
   return (ask-bid)/((ask+bid)/2.0)*10000.0;
}
bool FermerTout(string motif){
   ulong tk; bool ok=true;
   while(PositionOuverte(tk)){ if(!trade.PositionClose(tk)) ok=false; }
   JournalEvenement("FERMETURE", motif);
   return ok;
}

//---------------- auto-controle d'heure ------------------------------
// Premier saut de volume du jour: 1re barre des 9h00-9h59 ET dont le
// tick_volume >= InpFacteurSautVolume x mediane des volumes 8h00-9h29.
// Attendu a 9h30 +/- InpToleranceHeureMin. Sinon: pas de trade ce
// jour, alerte; reprise si le lendemain est coherent; arret total
// apres 3 jours consecutifs incoherents. Tolerance jamais silencieuse.
int ControleHeure(int jourCle){
   if((int)GVGet("HEURE_JOUR",0)==jourCle) return (int)GVGet("HEURE_ETAT",0); // 1=ok, -1=incoherent
   MqlRates barres[]; int n = CopyRates(S,PERIOD_M1,0,1500,barres);
   if(n<100) return 0; // pas encore jugeable
   ArraySetAsSeries(barres,true);
   double vols[]; int nv=0;
   for(int i=n-1;i>=0;i--){
      if(JourCle(barres[i].time)!=jourCle) continue;
      int m=MinuteNY(barres[i].time);
      if(m>=480 && m<570){ ArrayResize(vols,nv+1); vols[nv++]=(double)barres[i].tick_volume; }
   }
   if(nv<10) return 0;
   ArraySort(vols); double mediane = vols[nv/2]; if(mediane<=0) mediane=1;
   int minuteSaut=-1; long volSaut=0;
   for(int i=n-1;i>=0;i--){
      if(JourCle(barres[i].time)!=jourCle) continue;
      int m=MinuteNY(barres[i].time);
      if(m>=540 && m<600 && (double)barres[i].tick_volume >= InpFacteurSautVolume*mediane){ minuteSaut=m; volSaut=barres[i].tick_volume; break; }
   }
   datetime serveurOuverture = 0;
   for(int i=0;i<n;i++){ if(JourCle(barres[i].time)==jourCle && MinuteNY(barres[i].time)==minuteSaut){ serveurOuverture=barres[i].time; break; } }
   string detail = StringFormat("serveur=%s NY_calculee=%s premier_saut_volume=%s (minute ET %d, volume %I64d, mediane %.0f) tolerance=+/-%d min",
                                TimeToString(TimeTradeServer(),TIME_DATE|TIME_SECONDS), HeureNYStr(TimeTradeServer()),
                                minuteSaut>=0?TimeToString(serveurOuverture,TIME_DATE|TIME_MINUTES):"aucun", minuteSaut, volSaut, mediane, InpToleranceHeureMin);
   GVSet("HEURE_JOUR",jourCle);
   if(minuteSaut>=0 && MathAbs(minuteSaut-MIN_RANGE_DEB)<=InpToleranceHeureMin){
      GVSet("HEURE_ETAT",1); GVSet("HEURE_BAD_CONSEC",0);
      JournalEvenement("CONTROLE_HEURE_OK", detail);
      return 1;
   }
   GVSet("HEURE_ETAT",-1);
   double consec = ((int)GVGet("HEURE_BAD_DERNIER",0)==jourCle) ? GVGet("HEURE_BAD_CONSEC",0) : GVGet("HEURE_BAD_CONSEC",0)+1;
   GVSet("HEURE_BAD_CONSEC",consec); GVSet("HEURE_BAD_DERNIER",jourCle);
   JournalEvenement("CONTROLE_HEURE_INCOHERENT_AUCUN_TRADE_AUJOURDHUI", detail);
   Alert("ORB125: decalage d'heure incoherent, aucun trade aujourd'hui. ", detail);
   if(consec>=3){ GVSet("ARRET_TOTAL",1); g_arretTotal=true; JournalEvenement("ARRET_TOTAL","3 jours consecutifs incoherents (heure)"); Alert("ORB125: ARRET TOTAL apres 3 jours incoherents."); }
   return -1;
}

//---------------- dimensionnement (contrat reel du broker) -----------
// lot = (risque% x base) / perte d'1 lot entre entree et stop,
// perte lue par OrderCalcProfit (contrat reel), controlee par
// tick_value/tick_size. Arrondi AU-DESSOUS au pas; si < lot min:
// trade SAUTE et journalise, jamais force.
double CalculerLot(double prixEntree, double stop, bool &saute, string &pourquoi){
   saute=false; pourquoi="";
   double perteParLot=0.0;
   double profitTest=0.0;
   ENUM_ORDER_TYPE type = (stop<prixEntree)? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   if(OrderCalcProfit(type,S,1.0,prixEntree,stop,profitTest)) perteParLot = MathAbs(profitTest);
   double tv=SymbolInfoDouble(S,SYMBOL_TRADE_TICK_VALUE), ts=SymbolInfoDouble(S,SYMBOL_TRADE_TICK_SIZE);
   double point=SymbolInfoDouble(S,SYMBOL_POINT);
   double perteTick = (ts>0 && tv>0) ? (MathAbs(prixEntree-stop)/ts*tv) : 0.0;
   if(perteParLot<=0 && perteTick>0) perteParLot=perteTick;
   if(perteParLot<=0){ saute=true; pourquoi="perte par lot incalculable (OrderCalcProfit et tick_value)"; return 0.0; }
   if(perteTick>0 && MathAbs(perteParLot-perteTick)/perteParLot>0.05)
      JournalEvenement("ECART_CALCUL_LOT", StringFormat("OrderCalcProfit=%.2f tick=%.2f ecart>5%%, OrderCalcProfit retenu", perteParLot, perteTick));
   double montantRisque = BaseDeCalcul()*InpRisquePct/100.0;
   double lots = montantRisque/perteParLot;
   double lmin=SymbolInfoDouble(S,SYMBOL_VOLUME_MIN), lmax=SymbolInfoDouble(S,SYMBOL_VOLUME_MAX), pas=SymbolInfoDouble(S,SYMBOL_VOLUME_STEP);
   if(pas<=0 || lmin<=0){ saute=true; pourquoi="specifications de volume incoherentes"; return 0.0; }
   lots = MathFloor(lots/pas+1e-9)*pas;
   if(lots<lmin){ saute=true; pourquoi=StringFormat("lot calcule %.4f < lot minimum %.4f (risque %.2f, perte/lot %.2f)", lots, lmin, montantRisque, perteParLot); return 0.0; }
   if(lots>lmax) lots=lmax;
   if(lots>InpPlafondLot){ lots=MathFloor(InpPlafondLot/pas)*pas; if(lots<lmin){ saute=true; pourquoi="plafond de lot sous le lot minimum"; return 0.0; } }
   return NormalizeDouble(lots,2);
}

//---------------- initialisation ------------------------------------
int OnInit(){
   S = (InpSymbole=="" ? _Symbol : InpSymbole);
   PREFIXE_GV = StringFormat("ORB125_%I64d_%s_%I64d_", AccountInfoInteger(ACCOUNT_LOGIN), S, InpMagic);
   trade.SetExpertMagicNumber(InpMagic);
   if(InpRisquePct<=0 || InpRisquePct>RISQUE_PLAFOND_DUR){
      PrintFormat("ORB125: RisquePct %.2f refuse (plafond dur %.1f%%). ARRET.", InpRisquePct, RISQUE_PLAFOND_DUR);
      JournalEvenement("INIT_REFUSE", "RisquePct hors plafond dur 1%");
      return INIT_FAILED;
   }
   // --- specifications REELLES du symbole, imprimees et controlees ---
   long digits=SymbolInfoInteger(S,SYMBOL_DIGITS);
   double point=SymbolInfoDouble(S,SYMBOL_POINT), tickSize=SymbolInfoDouble(S,SYMBOL_TRADE_TICK_SIZE),
          tickValue=SymbolInfoDouble(S,SYMBOL_TRADE_TICK_VALUE), contract=SymbolInfoDouble(S,SYMBOL_TRADE_CONTRACT_SIZE);
   double vmin=SymbolInfoDouble(S,SYMBOL_VOLUME_MIN), vmax=SymbolInfoDouble(S,SYMBOL_VOLUME_MAX), vstep=SymbolInfoDouble(S,SYMBOL_VOLUME_STEP);
   long calcMode=SymbolInfoInteger(S,SYMBOL_TRADE_CALC_MODE);
   double spreadActuel = (double)SymbolInfoInteger(S,SYMBOL_SPREAD);
   string specs = StringFormat("symbole=%s digits=%I64d point=%g tick_size=%g tick_value=%g contract_size=%g lot_min=%g lot_max=%g lot_step=%g spread_actuel_points=%g calc_mode=%I64d base_capital=%s capital_initial_ref=%.2f decalage_serveur_moins_NY_min=%I64d",
      S,digits,point,tickSize,tickValue,contract,vmin,vmax,vstep,spreadActuel,calcMode,
      InpBaseCapital==BASE_COURANT?"COURANT (convention backtest)":"INITIALE_FIXE", CapitalInitial(),
      (long)((TimeTradeServer()-VersNY(TimeTradeServer()))/60));
   Print("ORB125 SPECS: ", specs);
   JournalEvenement("INIT_SPECS", specs);
   if(point<=0 || tickSize<=0 || tickValue<=0 || contract<=0 || vmin<=0 || vmax<vmin || vstep<=0 || digits<0){
      Print("ORB125: specifications du symbole incoherentes. ARRET. ", specs);
      JournalEvenement("INIT_REFUSE", "specifications incoherentes: "+specs);
      return INIT_FAILED;
   }
   g_arretTotal = (GVGet("ARRET_TOTAL",0.0)>0.5);
   g_dernierJourTraite = (int)GVGet("DERNIER_JOUR",0.0);
   JournalEvenement("INIT", StringFormat("arret_total_persistant=%s jour_dernier_trade=%d", g_arretTotal?"OUI":"non", g_dernierJourTraite));
   return INIT_SUCCEEDED;
}
void OnDeinit(const int raison){ JournalEvenement("DEINIT", "raison="+IntegerToString(raison)); }

//---------------- journal de cloture (deal de sortie) -----------------
void OnTradeTransaction(const MqlTradeTransaction& trans, const MqlTradeRequest& request, const MqlTradeResult& result){
   if(trans.type!=TRADE_TRANSACTION_DEAL_ADD || trans.deal==0) return;
   if(!HistoryDealSelect(trans.deal)) return;
   if(HistoryDealGetInteger(trans.deal,DEAL_MAGIC)!=InpMagic) return;
   if(HistoryDealGetString(trans.deal,DEAL_SYMBOL)!=S) return;
   ENUM_DEAL_ENTRY entree=(ENUM_DEAL_ENTRY)HistoryDealGetInteger(trans.deal,DEAL_ENTRY);
   if(entree!=DEAL_ENTRY_OUT) return;
   double prixSortie=HistoryDealGetDouble(trans.deal,DEAL_PRICE);
   double profit=HistoryDealGetDouble(trans.deal,DEAL_PROFIT);
   double swap=HistoryDealGetDouble(trans.deal,DEAL_SWAP);
   double commission=HistoryDealGetDouble(trans.deal,DEAL_COMMISSION);
   double theo=GVGet("P_THEO",0), exec=GVGet("P_EXEC",0), largeur=GVGet("P_LARGEUR",0), dist=GVGet("P_DIST",0);
   long sens=(long)GVGet("P_SENS",0);
   double rBacktest = (largeur>0 && sens!=0) ? sens*(prixSortie-exec)/largeur : 0.0;
   double rDistance = (dist>0 && sens!=0) ? sens*(prixSortie-exec)/dist : 0.0;
   ENUM_DEAL_REASON raison=(ENUM_DEAL_REASON)HistoryDealGetInteger(trans.deal,DEAL_REASON);
   string motif = (raison==DEAL_REASON_SL)?"stop":(raison==DEAL_REASON_EXPERT?"expert (15h59 ou garde-fou)":"autre");
   string ligne=StringFormat("TRADE_FERME;%s;%s;%I64d;%.5f;%.5f;%.2f;%.2f;%.2f;%.2f;%.2f;%.2f;%.2f;%.2f;%.1f;%.1f;%.2f;%.4f;%.4f;%.5f;%s;profit_net=%.2f",
      HeureNYStr(TimeTradeServer()), S, sens,
      theo, exec, GVGet("P_SLIPPAGE_BP",0), GVGet("P_SPREAD_IN",0), SpreadBp(),
      swap, commission, GVGet("P_LOT",0), GVGet("P_RISQUE_PCT",0), GVGet("P_RISQUE_EUR",0),
      dist/MathMax(SymbolInfoDouble(S,SYMBOL_POINT),1e-10), largeur/MathMax(SymbolInfoDouble(S,SYMBOL_POINT),1e-10),
      (largeur>0? (dist-largeur)/largeur*100.0:0.0), rBacktest, rDistance, prixSortie, motif, profit+swap+commission);
   Journal(ligne);
   GVSet("P_ACTIF",0);
}

//---------------- boucle principale ----------------------------------
void OnTick(){
   // --- reconnexion ---
   if(!TerminalInfoInteger(TERMINAL_CONNECTED) || !MQLInfoInteger(MQL_TRADE_ALLOWED)){
      if(!g_deconnecteSignale){ JournalEvenement("DECONNEXION_OU_TRADING_NON_AUTORISE","aucun ordre envoye"); g_deconnecteSignale=true; }
      return;
   }
   if(g_deconnecteSignale){
      ulong tk0; bool ouverte=PositionOuverte(tk0);
      JournalEvenement("RECONNEXION", StringFormat("resynchronisation: position_ouverte=%s jour_dernier_trade=%d arret_total=%s", ouverte?"OUI":"non", g_dernierJourTraite, g_arretTotal?"OUI":"non"));
      g_deconnecteSignale=false;
   }

   MqlRates actuelle[];
   if(CopyRates(S,PERIOD_M1,0,2,actuelle)<1) return;
   datetime serveur = actuelle[0].time;
   int jourCle = JourCle(serveur);
   int minute = MinuteNY(serveur);
   double capInit = CapitalInitial();
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   ulong ticket; bool enPosition = PositionOuverte(ticket);

   // --- garde-fou DD total (persistant) ---
   if(g_arretTotal) { if(enPosition) FermerTout("arret total persistant"); return; }
   if(capInit>0 && (capInit-equity)/capInit*100.0 >= InpSeuilDDTotalPct){
      FermerTout("GARDE-FOU DD total "+DoubleToString(InpSeuilDDTotalPct,1)+"% atteint");
      GVSet("ARRET_TOTAL",1); g_arretTotal=true;
      JournalEvenement("ARRET_TOTAL", "drawdown depuis capital initial >= seuil interne");
      Alert("ORB125: ARRET TOTAL, drawdown interne atteint.");
      return;
   }

   // --- changement de jour ET: memoriser le solde de debut de jour ---
   if((int)GVGet("JOUR_ACTIF",0)!=jourCle){
      GVSet("JOUR_ACTIF",jourCle);
      GVSet("EQUITY_DEBUT_JOUR", equity);
      GVSet("JOUR_BLOQUE",0);
   }

   // --- garde-fou perte journaliere (equity vs debut de jour) ---
   double eqDebut = GVGet("EQUITY_DEBUT_JOUR", equity);
   if(eqDebut>0 && (eqDebut-equity)/capInit*100.0 >= InpSeuilPerteJourPct){
      if(enPosition) FermerTout("GARDE-FOU perte journaliere "+DoubleToString(InpSeuilPerteJourPct,1)+"%");
      if(GVGet("JOUR_BLOQUE",0)<0.5){
         GVSet("JOUR_BLOQUE",1);
         JournalEvenement("JOUR_BLOQUE_PERTE", "perte journaliere >= seuil interne, aucun trade aujourd'hui");
      }
   }
   bool jourBloque = GVGet("JOUR_BLOQUE",0)>0.5;

   // --- sortie heure figee 15h59 ET (aucune position de nuit) ---
   if(enPosition && minute>=MIN_SORTIE){
      FermerTout("sortie 15h59 ET (regle figee)");
      return;
   }

   bool nouvelleBarre = (actuelle[0].time!=g_derniereBarre);
   if(nouvelleBarre) g_derniereBarre = actuelle[0].time;
   if(!nouvelleBarre) return;               // decisions sur barre cloturee uniquement
   if(enPosition || jourBloque) return;
   if(g_dernierJourTraite==jourCle) return;  // 1 trade par jour, persistant meme apres redemarrage
   if(minute<MIN_RANGE_FIN) return;

   // --- auto-controle d'heure (avant toute entree) ---
   if(ControleHeure(jourCle)!=1) return;

   // --- construction du range 9h30-9h59 ET du jour ---
   MqlRates barres[]; int n=CopyRates(S,PERIOD_M1,0,1500,barres);
   if(n<NB_BARRES_RANGE_MIN+5) return;
   ArraySetAsSeries(barres,true);
   double hi=0, lo=DBL_MAX, ouv=0; int nb=0;
   for(int i=n-1;i>=0;i--){
      if(JourCle(barres[i].time)!=jourCle) continue;
      int m=MinuteNY(barres[i].time);
      if(m>=MIN_RANGE_DEB && m<MIN_RANGE_FIN){
         if(nb==0) ouv=barres[i].open;
         hi=MathMax(hi,barres[i].high); lo=MathMin(lo,barres[i].low); nb++;
      }
   }
   if(nb<NB_BARRES_RANGE_MIN || ouv<=0 || hi<=lo) return; // aligne backtest: jour sans donnees suffisantes = pas de trade (feries sans barres inclus)
   double largeur = hi-lo;
   if(largeur/ouv*100.0 > LARGEUR_MAX_PCT){
      GVSet("DERNIER_JOUR",jourCle); g_dernierJourTraite=jourCle;
      JournalEvenement("JOUR_SAUTE_RANGE_TROP_LARGE", StringFormat("largeur=%.2f%% > %.1f%% (spec figee)", largeur/ouv*100.0, LARGEUR_MAX_PCT));
      return;
   }

   // --- entree: premiere barre cloturee apres 10h00 au-dela du range ---
   // barres[1] = derniere barre cloturee; on verifie qu'aucune barre
   // anterieure du jour (apres 10h00) n'avait deja casse (sinon le
   // signal est passe, on ne rattrape jamais un signal en retard).
   int sens=0; double clotureSignal=0; datetime heureSignal=0;
   for(int i=1;i<n;i++){
      if(JourCle(barres[i].time)!=jourCle) break;
      if(MinuteNY(barres[i].time)<MIN_RANGE_FIN) break;
      int s = (barres[i].close>hi)? 1 : (barres[i].close<lo)? -1 : 0;
      if(s!=0){ sens=s; clotureSignal=barres[i].close; heureSignal=barres[i].time; break; }
   }
   if(sens==0) return;
   // le signal doit etre la barre qui vient de cloturer (barres[1])
   if(heureSignal!=barres[1].time) { GVSet("DERNIER_JOUR",jourCle); g_dernierJourTraite=jourCle; JournalEvenement("SIGNAL_PASSE_NON_RATTRAPE","premier cassage anterieur a la barre courante"); return; }

   double stop = (sens==1)? lo : hi;
   double prixDemande = (sens==1)? SymbolInfoDouble(S,SYMBOL_ASK) : SymbolInfoDouble(S,SYMBOL_BID);
   if(prixDemande<=0) return;
   double point = SymbolInfoDouble(S,SYMBOL_POINT); if(point<=0) return;
   double distancePoints = MathAbs(prixDemande-stop)/point;
   double spreadBp = SpreadBp();
   bool saute=false; string pourquoi="";
   double lots = CalculerLot(prixDemande, stop, saute, pourquoi);
   // le jour est consomme quoi qu'il arrive (1 tentative par jour)
   GVSet("DERNIER_JOUR",jourCle); g_dernierJourTraite=jourCle;
   if(saute){ JournalEvenement("TRADE_SAUTE_LOT", pourquoi); return; }

   double slippageBp = (sens==1? (prixDemande-clotureSignal) : (clotureSignal-prixDemande))/clotureSignal*10000.0;
   GVSet("P_THEO",clotureSignal); GVSet("P_SENS",sens); GVSet("P_LARGEUR",largeur);
   GVSet("P_DIST",MathAbs(prixDemande-stop)); GVSet("P_SPREAD_IN",spreadBp); GVSet("P_SLIPPAGE_BP",slippageBp);
   GVSet("P_LOT",lots); GVSet("P_RISQUE_PCT", InpRisquePct); GVSet("P_RISQUE_EUR", BaseDeCalcul()*InpRisquePct/100.0);
   string alerteSpread = (spreadBp>InpSpreadAlerteBp)? " ALERTE_SPREAD>"+DoubleToString(InpSpreadAlerteBp,0)+"bp (journalise, aucun filtre)":"";
   bool ok = (sens==1)? trade.Buy(lots,S, prixDemande, stop, 0.0, "ORB125")
                      : trade.Sell(lots,S, prixDemande, stop, 0.0, "ORB125");
   double prixExec = prixDemande;
   ulong tk2; if(PositionOuverte(tk2)) prixExec = PositionGetDouble(POSITION_PRICE_OPEN);
   GVSet("P_EXEC",prixExec); GVSet("P_ACTIF",1);
   string ligne=StringFormat("ENTREE;%s;%s;%d;%.5f;%.5f;%.2f;%.2f;0;0;0;%.2f;%.2f;%.2f;%.1f;%.1f;%.2f;0;0;%.5f;stop_chez_broker=%.5f;%s%s",
      HeureNYStr(serveur), S, sens, clotureSignal, prixExec, slippageBp, spreadBp, lots,
      InpRisquePct, BaseDeCalcul()*InpRisquePct/100.0, distancePoints, largeur/point,
      (largeur>0?(MathAbs(prixDemande-stop)-largeur)/largeur*100.0:0.0), stop,
      ok?"ordre accepte":"ECHEC ORDRE "+IntegerToString((long)trade.ResultRetcode()), alerteSpread);
   Journal(ligne);
}
//+------------------------------------------------------------------+
