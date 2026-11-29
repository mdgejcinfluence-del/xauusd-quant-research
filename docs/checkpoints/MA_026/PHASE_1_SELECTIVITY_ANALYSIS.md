# Phase 1 — Les 19 contre 3 paniers par jour
OBSERVATION: la mecanique ouvre ~19 paniers/jour (mars-septembre:
3 008 paniers) et le bot reel ~3/jour sur sa fenetre observee
(30 sept-27 nov). Ces deux frequences ne portent pas sur les memes
periodes: la comparaison est structurelle, pas simultanee.
Registre des occasions: les 3 008 paniers REF-A horodates avec
caracteristiques pre-entree (REF_A_BASKET_FEATURES.csv, MA-024)
constituent la population B (occasions acceptees par la mecanique,
sans tri sur le resultat). La population A (entrees reelles) compte
172 episodes sur 59 jours. La population C n existe que dans la
fenetre du releve (MA-018/020); ailleurs, les occasions sont 'non
observees chez le trader', jamais 'refusees par le trader'.
MESURES d espacement: attente mediane du bot 146min (MA-016) contre
un remplissage quasi immediat des qu un panier se ferme chez la
mecanique. Compatibilites testees anterieurement: filtre economique
(non identifie), limite de capital (compatible, non prouvee), panier
unique (etabli des deux cotes), repos apres liquidation (attente
longue observee, regle non identifiee), rearmement interne (non
identifiable, MA-020). Aucune regle ne 'prouve' la frequence: la
reproduire numeriquement serait trivial et sans valeur.