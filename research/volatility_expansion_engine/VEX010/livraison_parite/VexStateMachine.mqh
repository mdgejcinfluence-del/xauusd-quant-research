// VEX v1 - Machine a 7 etats (portage de vex/state_machine.py)
// Transitions interdites (UNKNOWN->EXPANSION, NORMAL->EXPANSION sans TRANSITION,
// EXPANSION->CONTRACTION direct, sortie d'UNKNOWN autre que vers NORMAL)
// declenchent un diagnostic et sont refusees (pas d'exception bloquante en indicateur).
enum VexState { VS_NORMAL=0, VS_CONTRACTION=1, VS_TRANSITION=2, VS_EXPANSION=3,
                VS_EXPANSION_MATURE=4, VS_DECAY=5, VS_UNKNOWN=6 };
string VexStateName(VexState s)
{
   switch(s){ case VS_NORMAL: return "NORMAL"; case VS_CONTRACTION: return "CONTRACTION";
      case VS_TRANSITION: return "TRANSITION"; case VS_EXPANSION: return "EXPANSION";
      case VS_EXPANSION_MATURE: return "EXPANSION_MATURE"; case VS_DECAY: return "DECAY";
      default: return "UNKNOWN"; }
}
bool VexTransitionAllowed(VexState from, VexState to)
{
   if(from==VS_NORMAL)      return (to==VS_CONTRACTION||to==VS_TRANSITION||to==VS_UNKNOWN);
   if(from==VS_CONTRACTION) return (to==VS_NORMAL||to==VS_TRANSITION||to==VS_UNKNOWN);
   if(from==VS_TRANSITION)  return (to==VS_EXPANSION||to==VS_NORMAL||to==VS_UNKNOWN);
   if(from==VS_EXPANSION)   return (to==VS_EXPANSION_MATURE||to==VS_DECAY||to==VS_UNKNOWN);
   if(from==VS_EXPANSION_MATURE) return (to==VS_DECAY||to==VS_UNKNOWN);
   if(from==VS_DECAY)       return (to==VS_NORMAL||to==VS_CONTRACTION||to==VS_UNKNOWN);
   if(from==VS_UNKNOWN)     return (to==VS_NORMAL);
   return false;
}
class CVexStateMachine
{
public:
   VexState state, previous;
   int age, healthy_streak;
   CVexStateMachine(): state(VS_UNKNOWN), previous(VS_UNKNOWN), age(0), healthy_streak(0) {}
   bool Transition(VexState target, string &err)
   {
      if(target==state){ age++; return true; }
      if(!VexTransitionAllowed(state,target)){ err="Transition interdite refusee"; return false; }
      previous=state; state=target; age=0; return true;
   }
};
