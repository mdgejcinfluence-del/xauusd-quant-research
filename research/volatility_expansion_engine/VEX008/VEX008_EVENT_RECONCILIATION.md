# RÉCONCILIATION 1 049 / 1 032 (point de contrôle D)
La référence Python (1 049 détections = 1 032 événements + 12 faux
départs + 5 interruptions UNKNOWN, corpus et configuration de
VEX-007) est conservée comme référence de non-régression. Le
portage MQL5 reproduit la mécanique qui produit ces catégories
(détection, confirmation, interruption) ; la vérification chiffrée
sur le corpus exige l'exécution du moteur MQL5 sur les mêmes
239 328 barres, possible uniquement dans MT5 (script de parité
par fichiers fourni, entrée CSV compagnon généré pour le scénario
d'expansion ; le CSV complet du corpus peut être régénéré par le
même harnais). Toute divergence devra être localisée à la première
barre divergente — procédure décrite dans VEX008_PARITY_REPORT.
Aucun paramètre n'a été ajusté pour « retrouver » les chiffres.
