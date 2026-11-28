# Risque extrême de la géométrie grille (EXP-T3-2/T3-3, seq550–553)

Mesures issues des simulations Bid/Ask (paniers ouverts = latents de fin
de journée, censurés — jamais comptés comme gagnants) :

- Drawdown flottant maximal par panier : médiane 6–9 bp, **p95 ≈ 35–56 bp**
  selon segment/déclencheur ; le relevé réel montre des excursions
  adverses intra-panier jusqu'à **69,7 bp** (p90 : 13,5 bp).
- Exposition : jusqu'à 14 positions simultanées (plafond mesuré atteint
  dans 0,3–1,2 % des paniers simulés), volume cumulé réel observé
  jusqu'à 0,88 lot par épisode.
- Immobilisation : durées réelles jusqu'à ~15,5 h ; en simulation,
  médiane 16–54 min selon le déclencheur (le repli divise la durée par ~3).
- Scénarios de stress (déduits des distributions, non simulés en marge
  broker car les paramètres de marge du compte sont inconnus) : un
  mouvement directionnel prolongé sans retour transforme le DD p95 en
  perte réalisée à la liquidation forcée ; aucun stop ne borne la queue.
  L'élargissement du spread en crise dégrade directement la cible de
  +3,7 bp (déjà du même ordre que le spread aux impulsions : 2,2–2,5 bp).
- **Conclusion risque** : le taux de paniers gagnants (95–99 %) coexiste
  avec une queue de perte non bornée. Le capital minimal théorique doit
  couvrir au minimum l'excursion p95–max observée (~70 bp sur l'or à
  exposition cumulée maximale), sans garantie au-delà de l'observé.
  Aucune validation économique ne peut ignorer cette queue (Moteur I).
