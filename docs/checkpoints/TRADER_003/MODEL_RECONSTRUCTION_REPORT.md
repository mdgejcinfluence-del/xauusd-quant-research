# TRADER-003 — Reconstruction du modèle économique (jalon seq549–551)

## Confirmé (mesuré sur le relevé certifié, 374 trades, P/L réconcilié)
- Construction par **ajouts contre le prix** : 69/72 épisodes
  mono-directionnels ajoutent en monotone pendant que le prix évolue
  contre la position (médiane d'espacement 7,8 bp).
- **Sortie de panier groupée** : 171/172 épisodes positifs au niveau du
  groupe (98,3 % des paniers > 0, médiane +3,7 bp pondérés), malgré
  100 trades individuels perdants.
- **Aucun stop visible** : SL/TP à 0.00 sur 374/374.
- Deux gammes de volumes (0,06–0,09 ; 0,16–0,19), durées de quelques
  secondes à ~15 heures.

## Probable (compatible, non identifié)
- Mécanisme de type **grille de moyenne (averaging) sans stop** avec
  objectif de panier faible : EXP-T3-2 montre que cette géométrie seule,
  à déclencheur neutre, reproduit hors échantillon le profil « beaucoup
  de petits gains, queue de pertes latentes » (91,7 % de paniers fermés
  positifs, 8,3 % ouverts à −11/−17 bp médians). La géométrie explique
  la *forme*, pas nécessairement l'*avantage*.

## Réfuté
- Renforcements de conviction dans le sens du prix (T3-H2) : contredits
  par les ajouts contre-prix. Market-making bilatéral (T3-H3) : peu
  compatible (4 épisodes mixtes seulement).

## Non identifiable en l'état
- Le déclencheur d'entrée (timing) : le contexte tick n'existe que pour
  8 épisodes (20–27 nov 2026) et le fuseau du relevé est inconnu.
- L'avantage net de queue : les paniers ouverts du relevé sont absents
  par construction (opérations clôturées uniquement) — biais de
  sélection T3-H0 toujours ouvert.
- Prochaine expérience sélectionnée : **EXP-T3-3** — même géométrie,
  déclencheur conditionné par un repli préalable mesuré, contre
  déclencheur neutre, hors échantillon : discrimine géométrie vs timing.

Ancien trader (TRADER-CANDIDATE-002) conservé séparément, jamais mélangé.
Moteur I : aucune validation économique prononcée ; rien ici n'est une
stratégie rentable établie.
