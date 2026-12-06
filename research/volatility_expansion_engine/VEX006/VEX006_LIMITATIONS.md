# LIMITATIONS DE LA PHASE 1
- UNKNOWN fréquent sur le corpus de recherche (38 % des barres) :
  le profil strict de 60 jours + les mois non contigus rendent le
  score indisponible en début de segment isolé. Sur un flux continu
  réel, le profil dispose de ~60 observations par créneau : ce
  comportement est protecteur, pas un défaut de formule — mais il
  rend la comparaison brute à l'étude VEX-004 imparfaite (l'étude
  utilisait un historique de créneau non borné en jours : écart
  protocole/implémentation de l'étude, ici tranché pour la spec).
- Relecture : 1 049 détections / 1 032 événements EXPANSION contre
  2 365 alarmes « seuil » de l'étude (dev+eval) : écart expliqué
  (le moteur exige confirmation + cycle d'états complet, l'étude
  comptait chaque franchissement après réfraction) — même ordre de
  grandeur, pas une identité : à documenter comme référence de
  non-régression à tolérance, pas comme égalité exigée.
- Paramètres TO_CALIBRATE non calibrés (confirm_bars=3,
  min_state_bars=2, uncertainty_max=0,70 par défaut de conception).
- Percentile d'amplitude de persistance : null en v1 (module 8 partiel).
- Fuseau horaire toujours non confirmé ; spreads/slippage FTMO
  non mesurés ; aucune capacité de trading (par conception).
