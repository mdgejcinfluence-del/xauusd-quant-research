# Inventaire exact des sources (Axe A)
1. Ticks HFM (source primaire d'execution): export tick du
compte, 21 142 571 cotations du 2026-09-24 au 2026-11-30
(48 jours), timestamps a la milliseconde, Bid/Ask (ffill
separe lors du staging MA-048), spread quasi constant
(p50 0,34 USD). Ce sont des COTATIONS: aucun trade execute,
aucun volume de transaction exploitable, aucune profondeur.
Dataset prive Kaggle ma048-hfm-ticks-v2; fichier source
950 768 533 octets, MD5 consigne.
2. M1 HFM du meme compte (XAUUSDc1.csv): 66 124 barres
2026-09-23 -> 11-30, OHLC sur Mid implicite, features MA-045.
3. Proxy Dukascopy (autre fournisseur): corpus tick certifie
2010-2026 (348 partitions) + 22 journees partielles
oct.-nov. 2026 utilisees en MA-055; ecart de prix median
mesure a 0,97 USD contre le mid HFM (MA-043): jamais presente
comme le flux du compte.
4. Historique de positions du compte COPIEUR: statement HTML
(374 positions, MA-040), lot/1 000 USC median 0,0111, flux T
concurrents non identifies; ce n'est pas l'historique du
compte maitre et ses volumes ne sont pas le sizing source.
5. Reconstructions propres: paniers MA-043 (188), features
tick MA-048 (188/188), alignement statement-ticks a 0,03 USD
median (MA-058) — la synchronisation temporelle est bonne
(seconde contre milliseconde).
6. Non disponibles: trades executes, carnet/profondeur, flux
exact du serveur HFM au-dela de l'export, logs/parametres de
l'EA source, donnees exogenes 2026 alignees (MA-056), ticks
28 octobre (absents chez Dukascopy).