# MA-045 — Conclusion B: trigger partiellement confirme
Faits etablis sur les donnees HFM reelles completes: alignement
statement/M1 a decalage 0 (97,6% des prix dans leur bougie);
retournement 3m engage dans 81,9% des 188 premieres entrees;
trigger MA-044 v1 aux parametres figes: recall novembre
(validation) 0,725, erreur temporelle mediane 131 s, reduction
des faux positifs de 64,3% vs baseline MA-043 (1 418 faux signaux
contre 506), contre un recall de developpement de seulement
0,536 et un T3 d'octobre a 40/81. Le moteur complet fige produit
3,46x trop de paniers.
Selon les criteres du mandat, le seuil du Cas A est touche en
validation mais la dependance a la periode (developpement faible,
T3 d'octobre) et le ratio de paniers interdisent de conclure a
une confirmation forte: CONCLUSION B. Le retournement engage
explique une part significative et reelle du signal initial —
c'est desormais etabli sur HFM M1 — mais il manque un filtre
supplementaire (selectivite du flux T3 en regime d'octobre,
microstructure tick, ou regle d'etat entre paniers) que les
donnees M1 ne permettent pas d'identifier proprement.
La mecanique MA-043 reste validee; la strategie complete est
partiellement identifiee. Configuration figee livree:
iroharo_engine_hfm_m1_v1_frozen.yaml (statut partiellement
confirme). Aucune modification du trigger apres validation n'a
ete faite dans MA-045 (les manquees sont documentees, pas
corrigees). Prochaine etape eventuelle, hors mission: ticks
bid/ask HFM ou prospective avec cette configuration gelee.