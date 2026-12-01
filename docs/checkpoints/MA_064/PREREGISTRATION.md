# MA-064 — Preenregistrement (avant ouverture des donnees prospectives)

## Decision de perimetre (utilisateur)
Experience principale: replay chronologique du portefeuille
complet (positions simultanees, interactions entre paniers).
Replays isoles: secondaires (attribution), jamais une
validation du portefeuille.

## Politiques figees (parametres repris des artefacts MA-063, hashes dans FROZEN_POLICY_SPEC.json, sha256 e1c7549e...)
- P0: moteur de reference MA-058 (grille 3,0; delai min 300 s;
  max 10; edges 1,6/1,4/0,3; hard stop 35; age 24 h).
- P1: politique E exacte de MA-063 — score logistique dev,
  terciles dev; faible refuse (compte zero), moyenne reference,
  haute laisse-courir (edges 2,4/2,0/0,8, hard stop 50).
- P2: reference avec hard stop 50 pour tous.
- P3: combinaison exacte P1+P2 (moyenne passee en hard 50).
Aucun parametre reinterprete ni modifie silencieusement.

## Replay sequentiel obligatoire
Meme flux de candidats pour chaque politique, dans l'ordre
chronologique; etat de portefeuille propre a chacune; paniers
simultanes autorises et mesures; aucune politique ne voit les
resultats (presents ou futurs) d'une autre. Contraintes de
capital/marge: non documentees (MA-061) — non inventees;
l'exposition est mesuree, pas plafonnee par un capital fictif.

## Questions preenregistrees
1. P1 conserve-t-elle son avantage au niveau portefeuille?
2. Le stop 50 ameliore-t-il la robustesse ou transfere-t-il
   le risque (pertes extremes, depassements, durees,
   accumulation simultanee)? Ne pas conclure sur T1-B-001 seul.
3. P3 apporte-t-elle un avantage supplementaire?
4. Stabilite sur donnees prospectives jamais consultees?

## Etat des donnees au preenregistrement
Collecteur MA-062 verifie le jour meme: 0 fichier scelle,
manifeste vide, COLLECTE ARMEE. Aucune donnee prospective
(decembre 2026) n'existe encore; rien n'est consulte ni
fabrique. Le rejeu sequentiel sur novembre 2026 (deja lu)
est execute comme experience secondaire d'attribution et de
verification d'implementation, etiquete non vierge partout.
La question 4 reste ouverte jusqu'a ingestion scellee.
