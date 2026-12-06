# MRE001_ROBUSTNESS — grille figée seulement
- Horizons : nets négatifs aux 5 horizons, OOS et DEV.
- Sous-ensemble « barres peu figées » (frozen_share < 0,5, contrôle
  préenregistré contre l'artefact de σ sous-estimé) : n=168 OOS,
  médiane +2,46 bp, IC [−9,24 ; +9,79] — mieux en point, inutilisable
  en précision, et sous-ensemble descriptif : aucun verdict ne peut
  être rebâti dessus sans nouveau préenregistrement.
- Spread dégradé (proxy annonces) : 31 événements, −11,6 bp.
- Témoins appariés : −2,06 bp OOS ; l'écart MRE−témoin ≈ 0,9 bp est
  inférieur au spread médian payé.
- Anti-fuite/replay : CAUSALITY_AUDIT (200/200, hash identique).
Non testé (interdit) : autre ancre (VWAP impossible, prix seuls),
autre fenêtre de référence, seuil z différent, filtre de session,
confirmation d'entrée. Les tester maintenant serait du snooping.
