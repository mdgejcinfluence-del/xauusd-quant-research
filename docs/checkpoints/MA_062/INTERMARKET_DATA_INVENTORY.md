# Inventaire intermarche (Axe D)
Collecte executee en CI (run 46599198737, 3h02 — collecte
sequentielle lente, a paralleliser a l'avenir): connecteur
public Dukascopy (meme canal que le corpus XAU du projet,
gratuit, sans cle). USDJPY: 1 314 334 ticks bid/ask,
XAGUSD: 1 853 569 ticks, fenetre 2026-09-24 -> 11-30, heures
04-21 UTC, convertis en barres M1 mid. Ce sont des cotations
d'un fournisseur tiers (prix indicatifs), pas le flux HFM, et
des indices/prix calcules non executables chez le broker du
compte. DXY: non disponible chez Dukascopy; rendements US
intraday: aucune source gratuite propre (FRED journalier,
MA-056) — non collectes, documentes comme absents plutot que
remplaces par un proxy non declare. Synchronisation: memes
timestamps UTC que le corpus XAU Dukascopy; par rapport aux
ticks HFM, l'horloge est alignee a la seconde (limite connue:
deux flux, deux horloges de cotation).