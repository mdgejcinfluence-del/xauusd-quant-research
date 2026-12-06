//+------------------------------------------------------------------+
//| VEX_Measure.mq5 - Indicateur d'OBSERVATION VEX v1                |
//| Mesure et journalisation uniquement. AUCUNE capacite d'ordre:    |
//| un indicateur ne peut pas trader, et ce fichier n'appelle        |
//| aucune fonction de trading. Choix justifie dans VEX008.          |
//+------------------------------------------------------------------+
#property indicator_chart_window
#property indicator_buffers 1
#property indicator_plots 1
#property indicator_type1 DRAW_ARROW
#property indicator_label1 "VEX EXPANSION event"
#include "VexConfig.mqh"
#include "VexEngine.mqh"

input int InpProfileDays=60;
input int InpProfileMinObs=10;
input double InpScoreOn=2.0;
input bool InpVerboseLog=false;
input bool InpPrintHistoricalEvents=true; // evenements du rejeu initial (etiquetes [REPLAY])

CVexEngine engine;
double EventBuffer[];
int processed_up_to=-1; // dernier index (serie chronologique) deja traite
bool initial_replay_done=false; // faux pendant le premier balayage historique (VEX-009)

int OnInit()
{
   VexConfig cfg; cfg.LoadDefaults();
   cfg.profile_days=InpProfileDays; cfg.profile_min_obs=InpProfileMinObs; cfg.score_on=InpScoreOn;
   engine.Init(cfg);
   SetIndexBuffer(0,EventBuffer,INDICATOR_DATA);
   PlotIndexSetInteger(0,PLOT_ARROW,233);
   ArraySetAsSeries(EventBuffer,true);
   return(INIT_SUCCEEDED);
}
void OnDeinit(const int reason){ /* journal conserve dans Files/VEX via les Print du moteur */ }

int OnCalculate(const int rates_total, const int prev_calculated,
                const datetime &time[], const double &open[], const double &high[],
                const double &low[], const double &close[], const long &tick_volume[],
                const long &volume[], const int &spread[])
{
   if(rates_total<30) return(0);
   ArraySetAsSeries(time,false); ArraySetAsSeries(close,false);
   ArraySetAsSeries(high,false); ArraySetAsSeries(low,false); ArraySetAsSeries(spread,false);
   // Ne traiter que les barres CLOTUREES: la derniere barre (en formation) est exclue.
   int last_closed=rates_total-2;
   int from=(processed_up_to<0)? 0 : processed_up_to+1;
   for(int i=from;i<=last_closed;i++)
   {
      double ask_c=close[i]+spread[i]*_Point;
      VexState st=engine.ProcessBar(time[i], close[i], ask_c, high[i], low[i],
                                    high[i]+spread[i]*_Point, low[i]+spread[i]*_Point);
      EventBuffer[rates_total-1-i]=EMPTY_VALUE;
      if(engine.has_event)
      {
         EventBuffer[rates_total-1-i]=low[i];
         // Distinction VEX-009: rejeu historique d'initialisation vs nouvelle barre en temps reel.
         if(!initial_replay_done)
         {
            if(InpPrintHistoricalEvents)
               Print("VEX EVENT [REPLAY] ", engine.last_event.timestamp, " score=", DoubleToString(engine.last_event.seasonal_score,4),
                     " jump=", engine.last_event.jump_class, " U=", DoubleToString(engine.last_event.uncertainty,3));
         }
         else
            Print("VEX EVENT [LIVE] ", engine.last_event.timestamp, " score=", DoubleToString(engine.last_event.seasonal_score,4),
                  " jump=", engine.last_event.jump_class, " U=", DoubleToString(engine.last_event.uncertainty,3));
      }
      if(InpVerboseLog) Print("VEX bar ", TimeToString(time[i]), " state=", VexStateName(st));
   }
   if(last_closed>processed_up_to) processed_up_to=last_closed;
   if(!initial_replay_done && processed_up_to>=last_closed)
   {
      initial_replay_done=true;
      Print("VEX: rejeu historique termine (", processed_up_to+1, " barres). Les prochains evenements seront etiquetes [LIVE].");
   }
   return(rates_total);
}
