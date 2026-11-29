# Logique de sortie REF-C (depuis le code)
Deux sorties, evaluees a chaque barre M1 dans cet ordre effectif:
(1) cible: gain calcule sur le prix EXECUTABLE (Bid si long, Ask si
court) par rapport au prix moyen >= +3,7bp -> liquidation totale;
(2) stop: flottant sur mid <= -60bp -> liquidation totale (drapeau
stop). Si les deux franchissent sur la meme barre, la condition
evaluee par le code (gain>=cible OU stop) cloture le panier; le motif
enregistre distingue le stop. Censure: trou >10min ou fin des
donnees -> panier marque ouvert, resultat latent au dernier mid,
jamais compte comme profit ou perte realisee. Apres liquidation,
le systeme est plat et peut rouvrir des la barre suivante si le
signal est present.