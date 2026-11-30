# Revue critique — reponses aux dix questions obligatoires
1. Meta-Labeling adapte maintenant? Partiellement, et c'est le
point le plus fragile: le meta-labeling suppose un signal
primaire avec une habilete directionnelle (precision/rappel)
a filtrer. Nos primaires mesures ont une expectancy negative
dans toutes les regions testees (MA-050/051: PF 0,19 a 0,77).
Un filtre secondaire peut en principe isoler une poche positive,
mais avec une base anti-predictive et des centaines d'essais
possibles, le risque dominant devient la decouverte fortuite.
Le meta-labeling est donc admissible comme protocole de
SELECTION avec controle strict, pas comme machine a creer un edge.
2. Signaux primaires utilisables: les generateurs d'evenements
MA-050 (S1-S3) et MA-051 (C1-C4), rejouables a l'identique —
comme generateurs d'evenements dates, pas comme signaux valides.
3. Faut-il un univers plus large? Les evenements existent deja
par milliers (S3: 7 873 + 6 119 trades etiquetes dev+valid; C3:
4 041 + 4 156). Le nombre brut suffit; l'echantillon effectif,
apres chevauchement de labels de 5-15 min et autocorrelation,
est tres inferieur — c'est la contrainte reelle.
4. Triple-Barrier represente-t-il l'economie XAUUSDc? Oui si les
barrieres sont denominees en USD executables (TP/SL de l'ordre
de 0,8-3,0 USD contre spread 0,34) et l'horizon vertical borne
(<= 15 min au depart); les barrieres en pourcentage seraient
inadaptees a un spread quasi constant en USD.
5. Couts a integrer: spread reel (inclus par bid/ask), slippage
stresse 0,05/0,10 (protocole MA-048/050), commission 0 documentee
(statement) + variante conservative, aucun swap (verifie MA-040).
6. Features sans fuite: registre ci-joint (18 features); regles:
bougies M1 cloturees seulement pour le contexte, ticks strictement
anterieurs a l'evenement, quantiles de regime figes sur dev.
7. Nombre d'evenements suffisant? Brut oui (milliers), effectif
incertain: purged CV + embargo devront mesurer l'echantillon
effectif; deux mois couvrent peu de regimes.
8. Chevauchements => purged CV obligatoire: oui, labels de
5-15 min sur des evenements parfois separes de quelques minutes;
un K-Fold aleatoire serait une fuite massive (interdit deja).
9. Multiple testing controlable? C'est l'actif du depot: le
registre chaine (645 entrees) + les CSV exhaustifs MA-050/051
(296 configurations) rendent le nombre d'essais comptable, donc
DSR/PBO calculables — a condition d'enregistrer CHAQUE essai
MA-053 dans le meme registre avant lecture des resultats.
10. Validation independante restante: AUCUNE dans les donnees
actuelles. Novembre 2026 a servi en MA-048, MA-050 et MA-051;
le re-presenter comme vierge serait une faute methodologique.
Validation reelle = ticks HFM decembre 2026 et au-dela, collectes
sans avoir ete regardes, ou tout nouveau flux HFM non utilise.
Verdict de la revue: Cas B conditionnel — l'architecture est la
bonne reponse methodologique a nos echecs (elle transforme la
recherche en protocole falsifiable), executable apres les
composants manquants du plan; mais tout resultat produit avant
des donnees prospectives devra etre etiquete exploratoire,
jamais valide.