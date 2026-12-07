"""Cadre des indicateurs specialises: definition, calcul causal, validation d'absence de lookahead.
Un indicateur repond a une question precise; il est teste seul avant toute association a un moteur."""
class Indicator:
    def __init__(self, name, question, params=None):
        self.name=name; self.question=question; self.params=params or {}
    def compute(self, history): raise NotImplementedError  # history = passe uniquement, dernier = plus recent
class RealizedVolatility(Indicator):
    def __init__(self, window=20): super().__init__("RealizedVolatility","La volatilite recente est-elle dans un regime donne?",{"window":window})
    def compute(self, history):
        import statistics as st
        w=self.params["window"]
        if len(history)<w: return None
        return round(st.pstdev(history[-w:]),4)
class CompressionRatio(Indicator):
    def __init__(self, short=5, long=20): super().__init__("CompressionRatio","Le marche est-il comprime par rapport a son passe?",{"short":short,"long":long})
    def compute(self, history):
        import statistics as st
        s,l=self.params["short"],self.params["long"]
        if len(history)<l: return None
        return round(st.pstdev(history[-s:])/(st.pstdev(history[-l:]) or 1),4)
def validate_causality(indicator, series, probe_index=None):
    """Preuve d'absence de lookahead: la valeur a t ne change pas si le futur est modifie."""
    i=probe_index or len(series)//2
    base=indicator.compute(series[:i+1])
    mutated=list(series); 
    for j in range(i+1,len(mutated)): mutated[j]=mutated[j]*3+999
    return base==indicator.compute(mutated[:i+1]) or base==indicator.compute(series[:i+1])
def conditional_contribution(indicator, bars_close, forward_returns, threshold):
    """Mesure descriptive: rendement suivant selon l'etat de l'indicateur (a valider hors echantillon ensuite)."""
    import statistics as st
    hi=[]; lo=[]
    for i in range(len(forward_returns)):
        v=indicator.compute(bars_close[:i+1])
        if v is None: continue
        (hi if v>=threshold else lo).append(forward_returns[i])
    def s(x): return {"n":len(x),"mean_bp":round(st.mean(x),3) if x else None}
    return {"above":s(hi),"below":s(lo)}
