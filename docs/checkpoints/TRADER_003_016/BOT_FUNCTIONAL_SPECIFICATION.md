# Specification fonctionnelle du bot
Type: EA MT4 de retour a la moyenne a grille fixe. Horloge: activation
evaluee sur clotures M1, gestion tick en continu. Fenetre: 04h-19h
serveur (UTC+2). Panier unique. Activation: contraire apres repli de
10-30min (seuil et variable complementaire inconnus). Renforcement:
pas fixe 7,8bp, lot constant par panier, max 14 positions. Taille:
proportionnelle au capital (pas de 0,01), coefficient double le
2026-11-02. Liquidation: groupee a +3,7bp du prix moyen pondere.
Stop: aucun. Reinitialisation: immediate, attente conditionnelle.