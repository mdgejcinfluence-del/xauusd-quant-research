# MA-067 — Protocole prospectif A4/A5/A6 (enregistre, NON execute)

## Statut
Preparation scientifique uniquement. Aucune donnee prospective
n'existe (collecteur MA-062: 0 fichier scelle), aucune
validation n'est lancee, rien n'est fabrique ni simule.

## Question
A5 (allocation selective par budget de friction) et A6 (A5 +
renforcements gagnants conditionnels) conservent-elles leur
avantage sur des donnees reellement inedites — par la
selection economique et l'efficacite du capital apres couts,
et pas seulement par le volume engage? A4 reste la reference
historique gelee; elle n'est ni modifiee ni remplacee.

## Politiques gelees (parametres exacts et hashes: FROZEN_PARAMETERS.json, 5434d8e7...)
- A4 (MA-065, spec 1582d972...): allocation qualite x risque
  bornee 2,5, plafonds 120/80, ajouts gagnants +1,5/600 s/max 2.
- A5 (MA-066, spec 170dd6ed...): A4 moins les ajouts, modulee
  par le budget de friction (modes pilotes par la table dev:
  >=0,01 normal; 0,005-0,01 moitie sans ajout; <0,005 refus).
- A6: A5 + ajouts gagnants conditionnels (panier MODE1, spread
  courant <= mediane dev). Renforcements adverses: uniquement
  la grille gelee P1, rapportes separement des ajouts gagnants.
P0-P3 restent sous le protocole MA-064 (e1c7549e...), intact.

## Donnees admissibles et scellement
Exports tick HFM posterieurs au 2026-11-30, scelles par le
collecteur MA-062 (SHA-256/MD5, manifeste append-only).
Minimum preenregistre: 4 semaines et 1 000 candidats, sinon
verdict "donnees insuffisantes". Tout apprentissage (score,
terciles, table de friction) reste fige sur l'historique
anterieur au scellement; les donnees scellees ne servent
qu'a l'evaluation, en un seul passage.

## Comparaison et metriques preenregistrees
Memes opportunites, replay sequentiel, etats independants,
refus comptes zero. Profit brut et net aux scenarios de
friction 0 / 0,005 / 0,01 / 0,02 / 0,05 USD par position;
expectancy par candidat; PF par panier; friction de rupture
par position ponderee; drawdown realise et flottant; exposition
et positions simultanees maximales; nombre d'ajouts et leur
contribution nette (A6-A5); stabilite hebdomadaire; rendement
sur capitaux parametres 500/1 000/5 000 USD (scenarios, pas
des capacites HFM). Commissions/swaps/marge non documentes:
les couts sont des minorants, c'est ecrit dans le verdict
futur quel qu'il soit.

## Criteres de retenue (tous requis, aucun ajustement post-hoc)
1. PnL net a f=0,01 superieur a A4. 2. Friction de rupture
>= A4. 3. A6: contribution des ajouts positive apres friction.
4. Drawdown pas plus de 50% pire que A4. 5. >=60% de semaines
positives, aucune semaine > 50% du profit. 6. "Rentable"
exige un PnL net positif a f=0,02. 7. Avant ouverture:
reproduction des references historiques (P1 +89,25;
A4 +179,41); tout ecart arrete le protocole.

## Procedure future (un seul passage)
Ingestion scellee -> verification du manifeste -> verification
des hashes (protocole + moteurs) -> garde-fou
ma067_prospective_runner.py -> evaluation unique -> registre,
resultats negatifs inclus -> verdict selon les criteres.
