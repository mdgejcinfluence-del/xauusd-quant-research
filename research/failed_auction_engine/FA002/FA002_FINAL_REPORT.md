# FA002_FINAL_REPORT — Failed Auction Engine, étude d'événements préenregistrée
Protocole figé et hashé AVANT tout calcul (registre seq 792, commit
27675731 ; test de multiplicité n°131). Aucun seuil ajusté après
lecture. Anti-fuite : troncation 200/200, replay à hash identique.
## Réponses aux 9 questions du mandat
1. Phénomène présent sur XAUUSD ? **Oui** — sweeps quotidiens fréquents,
   excursion médiane 9,1 bp au-delà du niveau (OOS).
2. Détectable causalement ? **Oui** — 1 498 confirmés FA-A tous
   échantillons, confirmation à la clôture de réintégration, zéro fuite
   détectée par les tests imposés.
3. Fréquence suffisante ? **Oui** — 358 confirmés en OOS (critère ≥100).
4. Mouvement après confirmation significatif ? **Non dans le sens fade**
   : médiane net120 OOS −3,88 bp (IC95 [−9,03 ; −0,76]), négatif aux
   cinq horizons figés, et déjà négatif en brut (−1,86 bp).
5. Intéressant après coûts ? **Non** — le brut échoue avant les coûts ;
   scénarios de slippage hypothétiques : −4,38 à −5,88 bp.
6. Stable dans le temps ? **Stablement négatif** : DEV −2,44, OOS
   −3,88, 5 années sur 6 négatives ; VAL +0,50 non significatif.
7. L'OOS confirme-t-il ? Il confirme l'absence de mouvement fade
   exploitable ; le développement n'avait rien promis de positif.
8. Différent de VEX ? **Différent mais non exploitable** : avec ou sans
   expansion VEX concomitante, le fade perd (−1,66 / −2,88 bp). Pas un
   doublon de VEX ; pas une valeur ajoutée directionnelle non plus.
9. Données suffisantes pour construire le moteur ? La question devient
   sans objet pour un moteur de TRADING : ce sont les résultats, pas
   les données, qui ferment la porte (franchissements acceptés fades :
   −4,22 bp — la réintégration ne discrimine pas ; invalidation 50,8 %).
## Distinction imposée par le mandat
- Existence du phénomène : **démontrée**.
- Fiabilité de la détection : **démontrée** (causale, reproductible).
- Exploitabilité économique : **réfutée pour la définition primaire
  figée** — exactement le territoire déjà rejeté par le projet pour les
  fades de franchissement (FA-001 l'avait annoncé comme avertissement
  opposable ; la mesure le confirme, ce n'est pas une surprise maquillée).
## VERDICT : PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE
Conformément à la cartographie figée au préenregistrement (Q1 vrai,
Q2 faux). Aucune construction de moteur de trading Failed Auction
n'est justifiée sur cette base. FA-C/FA-D restent des candidates
documentées non testées ; ne pas les enchaîner maintenant serait de la
multiplicité déguisée — toute reprise exige un préenregistrement
nouveau et une justification qui ne soit pas « la primaire a échoué ».
Le phénomène reste utilisable comme ÉTIQUETTE descriptive (contexte),
au même titre que VEX mesure sans diriger — sans promesse de rentabilité.
profitable_edge = False. Démo uniquement. Aucun EA, aucun ordre.
