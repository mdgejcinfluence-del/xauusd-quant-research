# FA003_CONFIRMATION_AND_INVALIDATION — le cœur faible mesuré, et comment le penser
Fait mesuré FA-002 (original) : la confirmation par réintégration
seule est un filtre FAIBLE — 50,8 % des « rejets confirmés » sont
réfutés sous 2 h (clôture au-delà de l'extrême du sweep), 69 % de
retours au-delà du niveau sous 120 min. Toute architecture future
doit partir de ce fait, pas l'oublier :
- Une confirmation doit ajouter de l'INFORMATION à la réintégration :
  les candidates documentées sont (a) le temps passé hors niveau
  resté sous un plafond figé (non-acceptation), (b) l'absence de
  construction TPO hors niveau, (c) la traversée ultérieure d'un
  repère de structure (autre bord d'IB, POC-TPO) — chacune coûte du
  délai, et ce délai consomme le mouvement restant : le compromis
  confirmation/reste est LA grandeur à mesurer dans une étude future,
  avant toute conception de moteur.
- L'invalidation doit être symétrique et causale : acceptation
  tardive (construction hors niveau) ou clôture au-delà de l'extrême
  — jamais un stop « mental » non journalisé.
- Le timestamp de disponibilité reste la clôture de la barre qui
  satisfait la DERNIÈRE condition ; mesurer avant serait la fuite
  classique de cette famille (détecter sur sa propre confirmation).
Aucun seuil n'est figé ici (mission documentaire) : fenêtre
d'acceptation, plafonds de temps et repères devront être justifiés
par des conventions ex ante dans un futur préenregistrement, jamais
ajustés sur les résultats.
