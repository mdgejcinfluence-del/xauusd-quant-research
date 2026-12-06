// VEX v1 - Moteur (portage de vex/engine.py + data.py + uncertainty.py + execution.py)
// Chaine a vetos: qualite -> mesures -> desaisonnalisation -> detection (seuil simple)
// -> qualification -> machine a etats -> conditions d'execution -> evenement journalise.
// AUCUNE fonction d'ordre: ce fichier ne contient ni OrderSend ni CTrade.
#include "VexConfig.mqh"
#include "VexMeasures.mqh"
#include "VexStateMachine.mqh"

struct VexEvent
{
   string event_id, timestamp, state, previous_state, jump_class, execution_status;
   double rv_bp, bv_bp, jump_share, seasonal_score, percentile, spread_bp, uncertainty;
   int age_bars, past_episodes_n;
   double past_amplitude_median_bp;
};

class CVexEngine
{
private:
   VexConfig cfg;
   CVexStateMachine sm;
   double mids[], rets[], spreads[], highs[], lows[];
   datetime times[];
   int flags[];            // 0 OK, 1 GAP, 2 STALE, 3 BAD_SPREAD
   // historique saisonnier par creneau (liste chainee)
   int slot_head[288];
   double hist_rv[]; int hist_date[], hist_next[];
   // percentiles: scores passes tries
   double sorted_scores[]; datetime score_dates[]; double score_vals[];
   double past_spreads[];
   int last_alarm, warm, bar_count;
   double cusum;
   // episode en cours
   bool episode_active, episode_reached;
   double ep_start_mid, ep_hi, ep_lo, ep_amp;
   double completed_amps[];
   int stale_run;
   double PrevMid() { return (bar_count>0)? mids[bar_count-1] : EMPTY_VALUE; }
   int DateInt(datetime t){ MqlDateTime dt; TimeToStruct(t,dt); return dt.year*10000+dt.mon*100+dt.day; }
   int SlotOf(datetime t){ MqlDateTime dt; TimeToStruct(t,dt); return dt.hour*12+dt.min/5; }
   double SeasonalProfile(int slot, int cur_date, int &n_out)
   {
      double vals[]; int n=0;
      for(int e=slot_head[slot]; e>=0; e=hist_next[e])
      {
         int d=hist_date[e];
         // difference en jours via secondes
         datetime cur_t = StringToTime(StringFormat("%04d.%02d.%02d", cur_date/10000,(cur_date/100)%100,cur_date%100));
         datetime ent_t = StringToTime(StringFormat("%04d.%02d.%02d", d/10000,(d/100)%100,d%100));
         long days=(long)((cur_t-ent_t)/86400);
         if(d<cur_date && days<=cfg.profile_days && hist_rv[e]!=EMPTY_VALUE)
         { ArrayResize(vals,n+1); vals[n++]=hist_rv[e]; }
         if(n>cfg.profile_days+40) break;
      }
      n_out=n;
      if(n<cfg.profile_min_obs) return EMPTY_VALUE;
      return VexMedian(vals,n);
   }
public:
   VexEvent last_event; bool has_event;
   string log_lines[];
   CVexEngine(){ for(int i=0;i<288;i++) slot_head[i]=-1; last_alarm=-1000000000; warm=0; bar_count=0; cusum=0.0; episode_active=false; episode_reached=false; stale_run=1; has_event=false; }
   void Init(const VexConfig &c){ cfg=c; }
   VexState State(){ return sm.state; }

   // Traite UNE barre cloturee. Retourne l'etat courant.
   VexState ProcessBar(datetime ts, double bid_c, double ask_c,
                       double bid_h, double bid_l, double ask_h, double ask_l)
   {
      has_event=false;
      int age_at_check=sm.age; // age vu par les controles (miroir Python: lu avant le step)
      sm.age++;                // le step Python incremente l'age en debut d'etape (corrige VEX-011)
      int n=bar_count;
      ArrayResize(mids,n+1); ArrayResize(rets,n+1); ArrayResize(spreads,n+1);
      ArrayResize(highs,n+1); ArrayResize(lows,n+1);
      highs[n]=(bid_h==EMPTY_VALUE||ask_h==EMPTY_VALUE)? EMPTY_VALUE : (bid_h+ask_h)/2.0;
      lows[n]=(bid_l==EMPTY_VALUE||ask_l==EMPTY_VALUE)? EMPTY_VALUE : (bid_l+ask_l)/2.0;
      ArrayResize(times,n+1); ArrayResize(flags,n+1);
      times[n]=ts;
      double mid=(bid_c+ask_c)/2.0; mids[n]=mid;
      spreads[n]=(bid_c>0)? (ask_c-bid_c)/bid_c*10000.0 : EMPTY_VALUE;
      rets[n]=(n>0 && mids[n-1]>0 && mid>0)? MathLog(mid/mids[n-1]) : EMPTY_VALUE;
      // --- qualite (module 2) ---
      int flag=0;
      if(n>0 && mid==mids[n-1]) stale_run++; else stale_run=1;
      if(bid_c<=0 || ask_c<=0 || ask_c<bid_c) flag=3;
      else if(n>0 && (long)(ts-times[n-1])>cfg.max_gap_seconds) flag=1;
      else if(stale_run>=3) flag=2;
      flags[n]=flag;
      if(n==0 || flag==1) warm=0;
      warm++;
      bar_count++;
      int slot=SlotOf(ts); int cur_date=DateInt(ts);
      // --- mesures (modules 3, 6) ---
      double rv=EMPTY_VALUE, bv=EMPTY_VALUE;
      if(warm>cfg.rv_window_bars){
         rv=VexRealizedVol(rets,n,cfg.rv_window_bars);
         bv=VexBipowerVol(rets,n,cfg.rv_window_bars);
      }
      double js=VexJumpShare(rv,bv);
      string jclass=VexJumpClass(js,cfg.jump_share_max);
      // --- desaisonnalisation walk-forward (module 4): jour courant exclu ---
      int prof_n=0;
      double prof=SeasonalProfile(slot,cur_date,prof_n);
      double score=(rv!=EMPTY_VALUE && prof!=EMPTY_VALUE)? rv/prof : EMPTY_VALUE;
      // --- percentile conditionnel (module 5) ---
      while(ArraySize(score_dates)>0 && (long)(ts-score_dates[0])> (long)cfg.percentile_days*86400)
      {
         double old=score_vals[0];
         // retrait de la premiere occurrence dans sorted_scores
         int sz=ArraySize(sorted_scores);
         for(int i=0;i<sz;i++) if(sorted_scores[i]==old){ for(int j=i;j<sz-1;j++) sorted_scores[j]=sorted_scores[j+1]; ArrayResize(sorted_scores,sz-1); break; }
         int m=ArraySize(score_dates);
         for(int i=0;i<m-1;i++){ score_dates[i]=score_dates[i+1]; score_vals[i]=score_vals[i+1]; }
         ArrayResize(score_dates,m-1); ArrayResize(score_vals,m-1);
      }
      double pct=EMPTY_VALUE;
      if(score!=EMPTY_VALUE && ArraySize(sorted_scores)>=cfg.pct_min_obs)
      {
         int cnt=0, sz=ArraySize(sorted_scores);
         for(int i=0;i<sz;i++) if(sorted_scores[i]<=score) cnt++;
         pct=(double)cnt/sz;
      }
      if(score!=EMPTY_VALUE && score>0) cusum=MathMax(0.0, cusum+MathLog(score)-cfg.cusum_k); else cusum=0.0;
      // --- incertitude (module 12): 4 composantes comme le referentiel ---
      double u1=0.0; int w0=(n-cfg.rv_window_bars+1<0)?0:n-cfg.rv_window_bars+1;
      int cntf=0; for(int i=w0;i<=n;i++){ cntf++; if(flags[i]!=0) u1+=1.0; }
      u1=(cntf>0)? u1/cntf : 1.0;
      // u2: desaccord RV vs Parkinson (estimateur de controle), comme le referentiel
      double park=EMPTY_VALUE;
      if(warm>cfg.rv_window_bars){
         double s=0.0; bool ok=true;
         for(int i=n-cfg.rv_window_bars+1;i<=n;i++){
            if(highs[i]==EMPTY_VALUE || lows[i]==EMPTY_VALUE || lows[i]<=0){ ok=false; break; }
            double lh=MathLog(highs[i]/lows[i]); s+=lh*lh;
         }
         if(ok) park=MathSqrt(s/(4.0*MathLog(2.0)))*10000.0;
      }
      double u2;
      if(rv!=EMPTY_VALUE && rv>0 && park!=EMPTY_VALUE) u2=MathMin(1.0, MathAbs(rv-park)/rv);
      else u2=(rv!=EMPTY_VALUE)? 0.5 : 1.0;
      double u3=(prof_n>=cfg.profile_min_obs)? 0.0 : 1.0-(double)prof_n/cfg.profile_min_obs;
      // u4: vol-of-vol sur les plus grands scores tries (reproduction exacte du referentiel, bizarrerie assumee et documentee)
      double u4=0.5;
      int szs=ArraySize(sorted_scores);
      if(szs>=10){
         int m=(szs>=cfg.rv_window_bars)? cfg.rv_window_bars : szs;
         double mean=0.0; for(int i=szs-m;i<szs;i++) mean+=MathLog(sorted_scores[i]);
         mean/=m; double var=0.0;
         for(int i=szs-m;i<szs;i++){ double d=MathLog(sorted_scores[i])-mean; var+=d*d; }
         u4=MathMin(1.0, MathSqrt(var/m)/1.0);
      }
      double unc=MathMax(u1, 0.25*u1+0.25*u2+0.25*u3+0.25*u4 + 0.5*MathMax(u1,u3));
      unc=MathMin(1.0,unc);
      bool healthy=(flag==0 && score!=EMPTY_VALUE && warm>cfg.warmup_bars);
      bool alarm=(score!=EMPTY_VALUE && score>=cfg.score_on && (n-last_alarm)>=cfg.refractory_bars && !episode_active);
      // --- etat (module 9) ---
      VexState prev=sm.state;
      string err="";
      if(!healthy || unc>cfg.uncertainty_max)
      {
         if(sm.state!=VS_UNKNOWN) sm.Transition(VS_UNKNOWN,err);
         sm.healthy_streak=0;
      }
      else if(sm.state==VS_UNKNOWN)
      {
         sm.healthy_streak++;
         if(sm.healthy_streak>=cfg.recovery_bars) sm.Transition(VS_NORMAL,err);
      }
      else if(sm.state==VS_NORMAL || sm.state==VS_CONTRACTION)
      {
         if(alarm) sm.Transition(VS_TRANSITION,err);
         else if(pct!=EMPTY_VALUE && pct<=cfg.q_compression && sm.state==VS_NORMAL) sm.Transition(VS_CONTRACTION,err);
         else if(sm.state==VS_CONTRACTION && (pct==EMPTY_VALUE || pct>cfg.q_compression)) sm.Transition(VS_NORMAL,err);
      }
      else if(sm.state==VS_TRANSITION)
      {
         bool qualified=(score!=EMPTY_VALUE && score>=cfg.score_hold && jclass!="UNKNOWN_JUMP" && unc<=cfg.uncertainty_max);
         if(qualified) sm.Transition(VS_EXPANSION,err);
         else if(age_at_check>=cfg.confirm_bars) sm.Transition(VS_NORMAL,err);
      }
      else if(sm.state==VS_EXPANSION || sm.state==VS_EXPANSION_MATURE)
      {
         bool mature=false;
         if(episode_active){
            if(mid>ep_hi) ep_hi=mid; if(mid<ep_lo) ep_lo=mid;
            ep_amp=(ep_hi-ep_lo)/ep_start_mid*10000.0;
            double eff=(ep_start_mid>0)? MathAbs(MathLog(mid/ep_start_mid))*10000.0 : 0.0;
            double amp_pct=EMPTY_VALUE;
            int na=ArraySize(completed_amps);
            if(na>=5){ int c=0; for(int i=0;i<na;i++) if(completed_amps[i]<=ep_amp) c++; amp_pct=(double)c/na; }
            mature=(age_at_check>cfg.min_state_bars && ep_amp>0 &&
                    ((amp_pct!=EMPTY_VALUE && amp_pct>=cfg.maturity_amplitude_pct) || eff<cfg.efficiency_reflux_ratio*ep_amp));
         }
         if(sm.state==VS_EXPANSION && mature) sm.Transition(VS_EXPANSION_MATURE,err);
         else if(score!=EMPTY_VALUE && score<cfg.score_decay) sm.Transition(VS_DECAY,err);
      }
      else if(sm.state==VS_DECAY)
      {
         if(pct!=EMPTY_VALUE && pct<=cfg.q_compression) sm.Transition(VS_CONTRACTION,err);
         else if(score!=EMPTY_VALUE && score<cfg.score_decay && (pct==EMPTY_VALUE || pct<=cfg.q_normal)) sm.Transition(VS_NORMAL,err);
      }
      VexState cur=sm.state;
      if(cur==VS_TRANSITION && prev!=VS_TRANSITION)
      {
         last_alarm=n; episode_active=true; episode_reached=false;
         ep_start_mid=mid; ep_hi=mid; ep_lo=mid; ep_amp=0.0;
      }
      if(cur==VS_NORMAL || cur==VS_CONTRACTION || cur==VS_UNKNOWN)
      {
         if(episode_active && episode_reached)
         { int na=ArraySize(completed_amps); ArrayResize(completed_amps,na+1); completed_amps[na]=ep_amp; }
         episode_active=false;
      }
      if(cur==VS_EXPANSION && prev==VS_TRANSITION)
      {
         episode_reached=true;
         // --- conditions d'execution (module 11): separees de la detection ---
         string exec_status="EXEC_OK"; string causes="SLIPPAGE_NOT_MODELLED";
         if(spreads[n]==EMPTY_VALUE) exec_status="EXEC_BLOCKED";
         // evenement (module 13) + journal (module 14)
         last_event.event_id="VEX-"+IntegerToString((long)ts)+"-"+IntegerToString(n);
         last_event.timestamp=TimeToString(ts,TIME_DATE|TIME_SECONDS);
         last_event.state="EXPANSION"; last_event.previous_state=VexStateName(prev);
         last_event.jump_class=jclass; last_event.execution_status=exec_status;
         last_event.rv_bp=rv; last_event.bv_bp=bv; last_event.jump_share=js;
         last_event.seasonal_score=score; last_event.percentile=pct;
         last_event.spread_bp=spreads[n]; last_event.uncertainty=unc;
         last_event.age_bars=sm.age; last_event.past_episodes_n=ArraySize(completed_amps);
         last_event.past_amplitude_median_bp=(ArraySize(completed_amps)>0)? completed_amps[ArraySize(completed_amps)/2] : EMPTY_VALUE;
         has_event=true;
         int ln=ArraySize(log_lines); ArrayResize(log_lines,ln+1);
         log_lines[ln]="EVENT "+last_event.timestamp+" score="+DoubleToString(score,4)+" jump="+jclass+" exec="+exec_status+" causes="+causes;
      }
      // --- alimentation des historiques (passes uniquement) ---
      int hn=ArraySize(hist_rv); ArrayResize(hist_rv,hn+1); ArrayResize(hist_date,hn+1); ArrayResize(hist_next,hn+1);
      hist_rv[hn]=rv; hist_date[hn]=cur_date; hist_next[hn]=slot_head[slot]; slot_head[slot]=hn;
      if(score!=EMPTY_VALUE)
      {
         int sn=ArraySize(score_dates); ArrayResize(score_dates,sn+1); ArrayResize(score_vals,sn+1);
         score_dates[sn]=ts; score_vals[sn]=score;
         int sz=ArraySize(sorted_scores); ArrayResize(sorted_scores,sz+1);
         int pos=sz; while(pos>0 && sorted_scores[pos-1]>score){ sorted_scores[pos]=sorted_scores[pos-1]; pos--; }
         sorted_scores[pos]=score;
         if(spreads[n]!=EMPTY_VALUE){ int pn=ArraySize(past_spreads); ArrayResize(past_spreads,pn+1); past_spreads[pn]=spreads[n]; }
      }
      return cur;
   }
};
