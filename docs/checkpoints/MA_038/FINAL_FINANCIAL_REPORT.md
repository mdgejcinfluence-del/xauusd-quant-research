# Rapport financier final MA-038
QUESTION: REF-C aurait-il pu fonctionner avec 10 000 FCFA sur HFM
XAUUSDc en dimensionnement proportionnel, de mars a septembre 2026?
REPONSE CHIFFREE: NON. Capital initial 16,67 USD (a 600 FCFA/USD
hypothetique); ruine simulee le 2026-04-01 06:39:00; solde final du replay
-35,49 USD (avant stop-out reel qui l aurait interrompu plus tot);
rendement -313%. Mois par mois (MONTHLY_PERFORMANCE.csv): six
mois negatifs sur sept en argent (seul juillet est positif), alors
meme que les sept mois sont positifs en bp de panier. Cause etablie:
l esperance EN ARGENT du mecanisme combine au stop est negative
(+216 USD de gagnants contre -267 USD de paniers stoppes a volume
maximal), la ou son esperance EN BP PAR PANIER est positive. Le
trader reel, sans stop, laisse ses paniers profonds sortir au prix
moyen (171 episodes positifs sur 172 en argent): c est le stop —
notre protection — qui cristallise la perte en argent, au moment ou
le volume est maximal.