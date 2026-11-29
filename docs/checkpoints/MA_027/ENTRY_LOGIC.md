# Logique d entree REF-C (depuis le code)
Variables: mid=(Bid+Ask)/2 des barres M1 (dernier tick de la minute);
ret30 et ret3 = variations du mid sur 30 et 3 barres, en bp
(x10000). Decision a la cloture de la barre i (i>=31), uniquement si
aucun panier n est ouvert et si l heure serveur (UTC+3 du 29 mars au
25 octobre 2026, UTC+2 sinon) est dans [04h,19h). ACHAT si ret30<=-15
et ret3>=0; VENTE si ret30>=+15 et ret3<=-0. Prix d entree: Ask pour
un achat, Bid pour une vente, de la barre de decision. Donnees
manquantes (NaN): aucune entree. Trou >10min entre barres: pas
d entree sur la barre de reprise (le panier eventuel est censure).
Aucune information future: seuls les prix jusqu a la cloture i sont
utilises.