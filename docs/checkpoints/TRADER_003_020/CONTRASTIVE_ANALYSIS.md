# Analyse contrastive — faux jumeaux (28 entrees, 140 jumeaux)
Chaque entree a recu 5 jumeaux = plus proches non-entrees de sa fenetre
sur les 10 variables T0 standardisees. Distance du jumeau le plus
proche: mediane ~0,9 ecart standardise; 15/28 entrees ont un jumeau a
moins de 1,0 — des configurations quasi identiques a T0 ou le bot
n est pas entre. Test apparie des trajectoires T-30..T0 (part des
entrees plus extremes que la mediane de leurs jumeaux; 0,5 = rien):
- duree en zone extreme RSI: 0.54 — NON DISCRIMINANT
- nombre de franchissements de zone: 0.50 — NON DISCRIMINANT
- temps depuis le premier contact extreme: 0.37 — NON DISCRIMINANT (plutot inverse)
- repli minimal sur 30min: 0.50 — NON DISCRIMINANT
- meilleur retournement 3min des 10 dernieres minutes: 0.39 — NON DISCRIMINANT
- retournement 3min A T0: 0.79 — SEUL signal de sequence: les entrees ont un
  retournement courant plus fort que leurs jumeaux deja apparies,
  mais cette variable faisait partie de l appariement (distance
  multivariee imparfaite): signal FORTEMENT SOUTENU comme composante,
  pas comme regle suffisante.