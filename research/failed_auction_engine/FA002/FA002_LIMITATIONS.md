# FA002_LIMITATIONS
1. Une seule définition primaire testée (FA-A veille) + une secondaire
   descriptive (FA-B) : le verdict porte sur CES définitions causales,
   pas sur toute idée appelée « failed auction » par les praticiens.
2. Barres M5 depuis M1 : l'ordre intra-M5 des prix est inconnu ; sweep
   et réintégration intra-barre sont évalués à la clôture M5 (causal,
   mais plus grossier qu'un tick).
3. Fuseau horaire non confirmé : sessions = créneaux d'heure
   enregistrée. Aucun calendrier d'annonces : part des annonces non
   mesurée (documenté, pas comblé).
4. Corpus non contigu, 24–43 % de barres M1 figées : les niveaux de
   veille exigent ≥200/288 barres M5 ; un biais de sélection vers les
   jours « cotés » est possible et déclaré.
5. Tick volume absent, POC volume interdit (FA-001) : non utilisé.
6. Commission broker inconnue : non inventée ; sans effet ici puisque
   le brut médian est négatif.
7. Le sens fade est LA mesure préenregistrée du « mouvement restant
   après confirmation » ; d'autres usages (entrée dans le sens du
   retour au niveau, gestion par MFE) seraient de NOUVELLES hypothèses
   exigeant leur propre préenregistrement — non testées, non suggérées
   par les présents résultats.
8. Étude descriptive consommant le test de multiplicité n°131 : aucun
   alpha de stratégie n'est revendiqué ; profitable_edge reste False.
