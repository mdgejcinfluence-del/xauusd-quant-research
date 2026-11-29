# Contrat de donnees et d execution REF-C
DONNEES REQUISES: barres M1 horodatee UTC (sans fuseau), bid et ask
= dernier tick de chaque minute, source partitions certifiees
341-348 (schema tick timestamp_utc/bid/ask, SHA-256 au manifeste
MA-021). Unites: prix en unites XAUUSD du flux, ecarts en bp
(1bp = 0,01% du prix de reference indique). Convention temporelle:
decision a la cloture de minute; fenetre serveur reconstruite par
decalage saisonnier documente. Valeurs manquantes: barre absente =
pas de decision; trou >10min = censure du panier. Le moteur de
decision ne voit que les barres <= instant courant; le moteur
d execution simule au Bid/Ask de la barre de decision (hypothese
explicite, pas d acces intra-barre). Spread: celui des barres
(reel, dernier tick). Capital/marge/volumes reels: NON utilises
(lot unitaire abstrait) — toute conversion en rendement de compte
est interdite sans parametres externes.