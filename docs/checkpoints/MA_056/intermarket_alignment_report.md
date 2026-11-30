# Alignement temporel
Regle (manifeste du pack): feature_timestamp = available_at_utc
<= timestamp d'activation du cycle; jamais reference_date.
Controle execute: premier cycle MA-055 le 2026-10-05 22:00 UTC;
fin maximale des series exposees le 2020-01-19. Chevauchement:
nul (ecart de 6,7 ans). Meme en levant le scelle (interdit), la
granularite journaliere ne fournirait que des features de la
veille, pas les retours 5/15/60 minutes demandes — et ouvrirait
un risque de look-ahead par date de reference. Conclusion:
alignement impossible en l'etat, pour deux raisons independantes
(absence 2026 + granularite). Voir ALIGNMENT_CHECK.json.