# RAPPORT FINAL — Comment ce trader gagne (etat des preuves)
1. ENTREE: probablement sur repli contraire de court terme (15min),
   signe coherent sur les episodes alignes (n=7: insuffisant pour
   identifier). 2. DIRECTION: contraire au mouvement recent.
3. RENFORCEMENT: grille fixe 7,8bp, jusqu'a 14 positions, sans stop.
4. LIQUIDATION: groupee, a +3,7bp du prix moyen pondere (88% meme
   seconde). 5. FUSEAU: serveur UTC+2 (prouve par les prix).
6. RISQUE: queue non bornee (excursion observee 69,7bp; DD simule p95
   35-56bp); survie fonction du capital inconnu.
7. EDGE: NON IDENTIFIE — la geometrie reproduit la forme hors
   echantillon sans avantage net; le biais de selection du releve
   (clotures seules) reste ouvert.
Preuves manquantes decisives: (a) >=30 episodes alignes sur ticks pour
le declencheur; (b) positions ouvertes et historique pre-sept-2026;
(c) parametres de marge. Moteur I: validation refusee en l'etat.