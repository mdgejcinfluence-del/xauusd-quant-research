# RAPPORT DE DECISION MA-021
1. Les 66 partitions sont reellement presentes dans Kaggle: 66/66.
2. Identiques aux originaux: 66/66 SHA-256 conformes au manifeste.
3. Les 348 partitions sont exploitables (282 certifiees seq525 +
66 re-verifiees individuellement).
4. Janvier-fevrier 2026: CONTINUE ET CERTIFIEE (16,3M de ticks,
trou maximal = fermeture de week-end).
5. Backtest V1 reproduit sur cette periode: OUI, protocole gele
inchange, source certifiee.
6. Resultats: A +8 303bp (positif apres couts severes), B -1 579bp,
C +5 526bp (risque contenu), D +8 446bp. Voir ECONOMIC_PERFORMANCE.
7. Risque des renforcements: ils creent le resultat ET la queue
(-524bp de flottant mesure, paniers ouverts latents jusqu a -122bp
en A, -781bp en B).
8. V1 reproduit le comportement du bot: PARTIELLEMENT (geometrie,
liquidation, direction contrariante) mais pas sa selectivite
(~28 contre ~3 paniers/jour): ce n est pas une copie du bot.
9. Avantage economique: le mecanisme de grille contrariante, avec
ces parametres mesures, a ete profitable sur janvier-fevrier 2026
apres couts — une fenetre, un regime, une frequence differente du
bot. Le Moteur I conclut: MECANISME ECONOMIQUE ETAYE SUR UNE FENETRE
CERTIFIEE, EDGE NON VALIDE au sens du programme (robustesse
inter-regimes et conversion en rendement de compte non etablies).
10. Prochaine action justifiee: etendre le meme backtest gele aux
autres periodes certifiees du corpus (2010-2019 deja disponibles)
pour tester la stabilite inter-regimes — sans modifier V1.
Conclusion de mission: A — BACKTEST CONTINU RECEVABLE.