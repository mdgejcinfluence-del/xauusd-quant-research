# Mode B — simulation offline (proxy Dukascopy, septembre 2026)
Periode: le corpus certifie s arrete le 30 septembre 2026 et le
statement commence le 30 septembre: le recouvrement temporel est
d une journee (10 positions reelles). La simulation tourne sur
septembre (chauffe aout) sans pretendre evaluer octobre-novembre.
Resultats (lot 0,01, normalises): SIM_BASE 677 paniers (676 fermes),
net -6,91 USD, esperance par panier -0,010 USD (soit -1,02 USD par
unite de lot), taille moyenne 2,06 positions (reel: 1,99), max 10,
10 HARD_RISK_STOP (protection experimentale a 35 USD d excursion),
pire latent -4,07 USD. SIM_TRAIL (trailing de retour fort):
-7,09 USD: le trailing ne sert a rien ici, il est desactive en v1.
Le signal estime produit une structure de paniers proche de la
reelle (tailles comparables) sans son esperance — meme conclusion
que MA-042 par une autre entree: la gestion d inventaire se
reproduit, pas la selection.