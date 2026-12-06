//+------------------------------------------------------------------+
//| VexParityTest.mq5 - Script de parite (lecture seule de fichiers) |
//| Lit vex_vectors_input.csv (Files): ts;bid_c;ask_c;bid_h;bid_l;   |
//| ask_h;ask_l puis ecrit vex_vectors_output.csv: ts;state;event    |
//| A executer dans MT5 (glisser sur un graphique), puis comparer    |
//| la sortie au JSON de reference avec parity_harness.py.           |
//| Aucun ordre, aucun acces compte: lecture/ecriture de fichiers.   |
//+------------------------------------------------------------------+
#property script_show_inputs
#include "VexConfig.mqh"
#include "VexEngine.mqh"
input string InpInputFile="vex_vectors_input.csv";
input string InpOutputFile="vex_vectors_output.csv";
void OnStart()
{
   int hin=FileOpen(InpInputFile,FILE_READ|FILE_CSV|FILE_ANSI,';');
   if(hin==INVALID_HANDLE){ Print("VEX parity: fichier d'entree introuvable: ",InpInputFile); return; }
   int hout=FileOpen(InpOutputFile,FILE_WRITE|FILE_CSV|FILE_ANSI,';');
   if(hout==INVALID_HANDLE){ FileClose(hin); Print("VEX parity: sortie impossible"); return; }
   VexConfig cfg; cfg.LoadDefaults();
   // configuration reduite des vecteurs (identique au harnais Python, voir JSON)
   cfg.rv_window_bars=4; cfg.profile_min_obs=3; cfg.pct_min_obs=10; cfg.warmup_bars=4;
   cfg.refractory_bars=4; cfg.confirm_bars=3; cfg.min_state_bars=2; cfg.recovery_bars=2;
   CVexEngine engine; engine.Init(cfg);
   // en-tete: 7 champs a consommer (ts;bid_c;ask_c;bid_h;bid_l;ask_h;ask_l)
   for(int h=0;h<7;h++) FileReadString(hin);
   while(!FileIsEnding(hin))
   {
      string ts_s=FileReadString(hin);
      if(StringLen(ts_s)==0) break;
      double bid_c=FileReadNumber(hin), ask_c=FileReadNumber(hin);
      double bid_h=FileReadNumber(hin), bid_l=FileReadNumber(hin);
      double ask_h=FileReadNumber(hin), ask_l=FileReadNumber(hin);
      VexState st=engine.ProcessBar(StringToTime(ts_s),bid_c,ask_c,bid_h,bid_l,ask_h,ask_l);
      FileWrite(hout, ts_s, VexStateName(st), (engine.has_event? "EVENT":""));
   }
   FileClose(hin); FileClose(hout);
   Print("VEX parity: termine, sortie ecrite: ",InpOutputFile);
}
