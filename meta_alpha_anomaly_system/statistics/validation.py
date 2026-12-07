"""Moteur statistique: bootstrap par blocs, Benjamini-Hochberg, decoupage chronologique, holdout.
Regle: une decouverte exploratoire n est jamais presentee comme validee par le meme echantillon."""
import random, statistics as st
def block_bootstrap_ci(values, block=10, draws=2000, seed=20261207):
    if len(values)<30: return [None,None]
    rng=random.Random(seed); n=len(values); meds=[]
    blocks=[values[i:i+block] for i in range(0,n-block+1,block)]
    for _ in range(draws):
        sample=[]
        while len(sample)<n: sample+=blocks[rng.randrange(len(blocks))]
        meds.append(st.median(sample[:n]))
    meds.sort(); return [round(meds[int(.025*len(meds))],3),round(meds[int(.975*len(meds))],3)]
def benjamini_hochberg(pvals, alpha=0.05):
    m=len(pvals); order=sorted(range(m),key=lambda i:pvals[i]); rejected=[False]*m; kmax=-1
    for rank,i in enumerate(order,1):
        if pvals[i]<=rank/m*alpha: kmax=rank
    for rank,i in enumerate(order,1):
        if rank<=kmax: rejected[i]=True
    return rejected
def chronological_split(rows, train=0.6, valid=0.2):
    n=len(rows); a=int(n*train); b=int(n*(train+valid))
    return rows[:a],rows[a:b],rows[b:]  # train, validation, holdout final (ne jamais utiliser pour choisir)
def approx_pvalue(effect, sd, n):
    """p approximatif normal bilateral sur la moyenne (documente comme approximation)."""
    import math
    if not sd or not n: return None
    z=abs(effect)/(sd/math.sqrt(n)); return round(math.erfc(z/math.sqrt(2)),6)
