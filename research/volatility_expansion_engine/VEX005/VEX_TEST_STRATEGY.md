# STRATÉGIE DE TESTS (avant tout usage)
1. Unitaires par module sur séries synthétiques à vérité connue :
   variance constante (RV doit la retrouver), saut injecté
   (J→1, classe JUMP_DOMINANT), saisonnalité pure (le score doit
   rester ~1 : aucun « événement » sur la seule horloge),
   compression puis expansion graduelles (traversée d'états),
   trous (UNKNOWN), prix figés (STALE→UNKNOWN).
2. Anti-fuite : test de troncature — recalculer sur l'historique
   coupé à T doit reproduire exactement les événements ≤ T ;
   replay barre par barre vs calcul en bloc : identité exigée ;
   parité Python/MQL5 sur les mêmes vecteurs (tolérance numérique
   documentée).
3. Reproductibilité : double exécution ⇒ journaux identiques
   (hash comparé) ; configuration hashée dans chaque événement.
4. Non-régression : le jeu de vecteurs est versionné ; tout
   changement de formule casse volontairement un test daté.
5. Relecture historique de référence : les 34 mois de l'étude
   doivent reproduire les ordres de grandeur VEX-004 (alarmes,
   amplitudes) à la configuration de l'étude — écart expliqué ou bloquant.
6. Performance : budget < 5 ms/barre M5 (poste standard), mémoire
   bornée par les tampons de configuration.
Aucun test ne mesure une rentabilité : VEX n'a pas de direction en v1.
