# RAPPORT FINAL — Le bot TRADER_003
1. TYPE: Expert Advisor MT4 de retour a la moyenne a grille fixe,
   panier unique, parametres stables sur la periode.
2. DECLENCHEUR: decision a la cloture de barre (62/374 ouvertures a la
   seconde :00), apres repli/rebond contraire (signe 15min negatif
   7/7 episodes alignes); seuil exact non identifie.
3. DIRECTION: contraire au mouvement recent; Sell majoritaires.
4. RENFORCEMENTS: pas fixe 7,8bp, lot CONSTANT (aucune martingale),
   max 14 positions.
5. GESTION: prix moyen pondere du panier, exposition lineaire.
6. LIQUIDATION: totale et groupee a +3,7bp du prix moyen (88% meme
   seconde), surveillance continue, AUCUN stop.
7. CONDITIONS FAVORABLES: fenetre 04h-19h (UTC+2), volatilite
   legerement elevee, retours a la moyenne frequents.
8. RESULTATS POSITIFS: beaucoup de petits retours encaisses; le releve
   ne contient ni panier ouvert ni periode de derive fatale.
9. RISQUES: derive prolongee sans retour = risque de ruine non borne;
   survie fonction du capital (marge inconnue).
10. REPRODUCTION: comportement oui (architecture specifiee); avantage
    economique NON demontre. Moteur I: validation refusee en l'etat.
Preuve manquante decisive: >=30 episodes alignes sur ticks pour le
seuil d'activation, positions ouvertes, parametres de marge.