# Event Universe — design
Principes: tous les evenements detectes sont conserves (jamais
seulement les trades executes); id unique
EVT-<famille>-<timestamp ms>-<side>; champs obligatoires:
timestamp, side candidat, bid/ask a l'evenement, spread, famille,
parametres de generation (figes et versionnes), horizon de label.
Familles bornees (reprise des generateurs existants, parametres
figes de MA-050/051): excursion locale + rejet (S1), cloture M1
extreme (S3/C3), breakout acceptance (C1), pullback continuation
(C2), expansion de volatilite (C4), extension + retracement
(S2). Frequences attendues: 1 000 a 8 000 evenements par famille
sur deux mois (mesure MA-050/051). Risque de chevauchement:
eleve a l'interieur d'une famille (cooldown 15 min deja applique)
et entre familles (un meme mouvement genere S1, C1, C4...):
la purge doit donc operer sur les intervalles de labels toutes
familles confondues, et l'unite d'echantillonnage pour le DSR
est l'evenement, pas la configuration. Generation deterministe,
rejouable depuis les parquets Kaggle, hash des parquets consigne.