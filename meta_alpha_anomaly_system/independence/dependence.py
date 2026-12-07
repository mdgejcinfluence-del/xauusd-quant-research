"""Moteur de dependance: pas seulement Pearson. Co-pertes et queues comptent."""
import statistics as st
def pearson(x,y):
    if len(x)!=len(y) or len(x)<3: return None
    mx,my=st.mean(x),st.mean(y); num=sum((a-mx)*(b-my) for a,b in zip(x,y))
    den=(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**0.5
    return round(num/den,3) if den else None
def co_loss_rate(x,y):
    """Part des observations ou les deux series perdent simultanement."""
    pairs=[(a,b) for a,b in zip(x,y)]
    if not pairs: return None
    return round(sum(1 for a,b in pairs if a<0 and b<0)/len(pairs),3)
def classify_dependence(mechanism_same, corr, co_loss):
    if mechanism_same: return "SAME_MECHANISM_NOT_INDEPENDENT"
    if corr is not None and abs(corr)>0.5: return "HIGHLY_CORRELATED"
    if co_loss is not None and co_loss>0.35: return "TAIL_DEPENDENT"
    return "POTENTIALLY_COMPLEMENTARY"
