# ARCHITECTURE FINALE VEX (après étude)
Chaîne à vetos, inchangée dans son principe, précisée par l'étude :
Données M1/M5 bid/ask clôturées → Qualité (veto, UNKNOWN) →
Mesure RV60+BV60 → Désaisonnalisation walk-forward par créneau →
Régime (percentiles conditionnels) → Détection SEUIL SIMPLE sur
score désaisonnalisé (D8 tranchée ; CUSUM en recherche seulement)
→ Qualification (persistance, part de sauts, maturité relative) →
Machine à états (7 états, hystérésis, durées relatives) →
Conditions d'exécution (spread par état/créneau mesurés, veto
créneau 21h-23h heure enregistrée tant que le fuseau n'est pas
confirmé) → Événement journalisé. Direction : module optionnel
ABSENT par défaut (D10). Incertitude : score attaché à chaque état.
Aucun chemin ne contourne Qualité ni Exécution. Gemini : annexe
future seulement (contraintes du fondateur consignées : gratuit,
événementiel, plafonné, sans donnée propriétaire inutile,
politique de repli si quota épuisé — AUCUNE implémentation ici).
