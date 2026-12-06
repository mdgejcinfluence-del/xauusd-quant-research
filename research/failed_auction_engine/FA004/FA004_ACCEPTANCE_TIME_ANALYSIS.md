# FA004_ACCEPTANCE_TIME_ANALYSIS — la dimension temporelle discrimine, mais à l'envers
Classification (fenêtre 12 barres après tentative, niveaux veille) :
A∪B (réintégrés, = contrôle FA-002) 1 498 ; dont B (réintégration
sans acceptation, closes_beyond ≤ 2) 986 et A-part (réintégration
après ≥3 clôtures au-delà) 512 ; C (acceptation temporelle, ≥6
clôtures au-delà sans réintégration) 3 158 ; U (indécis) 0.
La dimension temporelle n'est pas neutre — elle trie les trajectoires,
mais dans le sens OPPOSÉ à l'hypothèse de travail :
- Invalidation sous 24 h (clôture au-delà de l'extrême de la
  tentative) : B **59,5 %** contre A-part 35,4 %. Les tentatives qui
  n'ont pas construit au-delà du niveau sont PLUS susceptibles de
  repartir au-delà de l'extrême que celles qui y ont passé du temps.
  Lecture sobre : une occupation même brève signale un intérêt réel
  des deux côtés ; l'aller-retour sans occupation ressemble davantage
  à un balayage dans un marché qui n'a pas fini de repricer — le
  « rejet » n'y est pas plus propre, il est moins stabilisé.
- Le fade post-réintégration (mesure FA-002) : B −5,11 bp net120 OOS
  contre −3,88 (A∪B) et −2,58 (A-part). Sélectionner les échecs
  d'acceptation temporelle AGGRAVE le fade au lieu de le purifier.
Conclusion de l'axe : l'information temporelle existe (les
distributions diffèrent, l'invalidation le montre) mais elle ne
valide pas le mécanisme espéré « pas d'acceptation → rejet plus
fiable ». Elle le contredit sur XAUUSD M5, dans cette définition figée.
