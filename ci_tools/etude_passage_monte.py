import numpy as np, json
rng = np.random.default_rng(20261205)
COST_R = 0.05          # cout par trade, en R (hypothese declaree)
TRADES_JOUR = 3
MAX_TRADES = 3000
N = 6000
RISQUES = [0.25, 0.5, 1.0, 2.0, 5.0]   # % du compte risque par trade (perte = -1R)
EDGES = {"sans_avantage_net_-0.05R": -0.05, "petit_+0.05R": 0.05, "moyen_+0.10R": 0.10}
# regles: (cible%, DDstatique%, perte_jour%, jour_terminal?, phases)
REGLES = {
 "HyperGrowth_pause": dict(cibles=[10.0], dd=6.0, jour=3.0, terminal=False),
 "Variante_terminaison_jour": dict(cibles=[10.0], dd=6.0, jour=3.0, terminal=True),
 "FTMO_2etapes": dict(cibles=[10.0, 5.0], dd=10.0, jour=5.0, terminal=True),
}
def simuler(regle, risque, e_net):
    p = (1 + (e_net + COST_R)) / 2  # brut tel que net = brut - cout
    cible_tot = regle["cibles"]
    phase = np.zeros(N, dtype=int)
    eq = np.zeros(N); jour_debut = np.zeros(N); dans_jour = np.zeros(N, dtype=int)
    actif = np.ones(N, dtype=bool); passe = np.zeros(N, dtype=bool); mort_jour = np.zeros(N, dtype=bool)
    for t in range(MAX_TRADES):
        idx = np.where(actif)[0]
        if len(idx) == 0: break
        gain = rng.random(len(idx)) < p
        x = np.where(gain, 1.0 - COST_R, -1.0 - COST_R) * risque
        eq[idx] += x
        # DD statique (depuis le capital initial de la phase)
        dd_hit = eq[idx] <= -regle["dd"]
        # perte journaliere (depuis le debut de journee)
        perte_j = eq[idx] - jour_debut[idx]
        jour_hit = perte_j <= -regle["jour"]
        if regle["terminal"]:
            morts = idx[jour_hit]
            actif[morts] = False; mort_jour[morts] = True
            survivants = idx[~jour_hit]
        else:
            # pause: journee terminee prematurement, pas d'elimination
            survivants = idx
        # DD statique elimine (sauf ceux deja morts ce pas: meme effet)
        m_dd = idx[dd_hit]; actif[m_dd] = False
        # cible de la phase
        ph = phase[idx]
        cible_act = np.array([cible_tot[min(v, len(cible_tot)-1)] for v in ph])
        hit = eq[idx] >= cible_act
        for k in idx[hit]:
            if not actif[k] and k in m_dd: continue
            if phase[k] < len(cible_tot) - 1:
                phase[k] += 1; eq[k] = 0.0; jour_debut[k] = 0.0; dans_jour[k] = 0; actif[k] = True
            else:
                passe[k] = True; actif[k] = False
        # compteur de jour
        dans_jour[idx] += 1
        if not regle["terminal"]:
            # ceux en pause: on saute a demain (leur compteur se reinitialisera)
            paused = idx[jour_hit & ~dd_hit]
            dans_jour[paused] = TRADES_JOUR
        fin_jour = idx[dans_jour[idx] >= TRADES_JOUR]
        dans_jour[fin_jour] = 0; jour_debut[fin_jour] = eq[fin_jour]
    return passe.mean(), mort_jour.mean()

# Survie financee 6 mois (126 jours = 378 trades), meme regles sans cible
def survie(regle, risque, e_net, jours=126):
    p = (1 + (e_net + COST_R)) / 2
    eq = np.zeros(N); jour_debut = np.zeros(N); actif = np.ones(N, dtype=bool)
    for j in range(jours):
        for _ in range(TRADES_JOUR):
            idx = np.where(actif)[0]
            if len(idx)==0: break
            gain = rng.random(len(idx)) < p
            eq[idx] += np.where(gain, 1.0-COST_R, -1.0-COST_R) * risque
            mort = idx[(eq[idx] <= -regle["dd"]) | ((eq[idx]-jour_debut[idx]) <= (-regle["jour"] if regle["terminal"] else -1e9))]
            actif[mort] = False
            if not regle["terminal"]:
                pj = idx[(eq[idx]-jour_debut[idx]) <= -regle["jour"]]
                # pause: reste du jour saute -> approxime en arretant la journee pour eux: on les gele via eq inchangee (simplification: jour suivant gere hors boucle) -- ici on continue, borne par dd seul
        jour_debut = eq.copy()
    gain_fin = np.where(actif, np.maximum(eq, 0.0), 0.0)
    return actif.mean(), gain_fin.mean()  # survie, profit moyen % (0 si mort)

res = {}
for nom_r, regle in REGLES.items():
    res[nom_r] = {}
    for nom_e, e in EDGES.items():
        ligne = {}
        for r in RISQUES:
            pp, mj = simuler(regle, r, e)
            ligne[str(r)] = {"P_passage": round(float(pp),4), "dont_mort_jour": round(float(mj),4)}
        res[nom_r][nom_e] = ligne
        print(nom_r, nom_e, ligne, flush=True)
res_survie = {}
for nom_r, regle in REGLES.items():
    res_survie[nom_r] = {}
    for nom_e, e in EDGES.items():
        l2 = {}
        for r in [0.5, 1.0, 2.0]:
            s, g = survie(regle, r, e)
            l2[str(r)] = {"survie_6mois": round(float(s),4), "profit_moyen_pct_compte": round(float(g),3)}
        res_survie[nom_r][nom_e] = l2
        print("SURVIE", nom_r, nom_e, l2, flush=True)
json.dump({"passage": res, "survie": res_survie, "params": {"cout_R": COST_R, "trades_par_jour": TRADES_JOUR, "max_trades": MAX_TRADES, "chemins": N, "graine": 20261205}}, open("/tmp/etude/resultats.json","w"), indent=1)
print("OK")
