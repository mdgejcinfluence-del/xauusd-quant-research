# SAISONNALITÉ INTRADAY — comment la retirer (le piège n°1 de VEX)
Fait établi : à heure fixe, le marché a une volatilité typique
(forme en U sur indices : ouverture et clôture fortes, creux de
mi-journée ; sur FX : rotation Londres/New York ; pics aux annonces
de 8h30 ET). Un détecteur naïf « découvrira » une expansion chaque
jour à 9h30 et à 15h45 : c'est la fausse expansion F1.

Méthode de désaisonnalisation proposée (à valider, pas à supposer) :
1. Estimer, par instrument, le profil médian de volatilité par
   intervalle de 5 min (ou par heure), sur une fenêtre d'APPRENTISSAGE
   uniquement, avec estimateur robuste (médiane, pas moyenne :
   les chocs ne doivent pas gonfler le profil).
2. Rendement désaisonnalisé = rendement brut / facteur d'intervalle
   (modèle multiplicatif Andersen-Bollerslev) ; toute détection
   porte sur la série désaisonnalisée.
3. Ré-estimer le profil en walk-forward (jamais avec le futur) ;
   gérer séparément les semaines de bascule DST US/Europe.
4. Annonces macro : sans calendrier fiable, on ne « corrige » pas ;
   on JOURNALISE l'heure (8h30 ET) comme contexte, et la classe F4
   (choc d'annonce) s'applique via la signature post-événement.
Test de la couche : après désaisonnalisation, l'autocorrélation
des rendements absolus aux retards d'un jour doit s'effondrer sur
données calmes simulées ; sinon la couche est rejetée.
