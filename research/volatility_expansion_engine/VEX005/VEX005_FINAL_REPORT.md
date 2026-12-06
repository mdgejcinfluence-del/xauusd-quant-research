# RAPPORT FINAL VEX-005 — conception technique définitive
Livrables : 14 documents dans research/volatility_expansion_engine/VEX005/
(architecture, spécification mathématique, contrats des 14 modules,
machine à états, contrat de données, schéma JSON de sortie avec
validation, configuration, conditions d'exécution, modèle
d'incertitude, erreurs, tests, plan d'implémentation, limitations).
Décisions de conception tranchées et justifiées :
- Cœur déterministe Python de référence + portage MQL5 des
  statistiques récursives, parité par vecteurs de test communs
  (DLL externe écartée et révisable seulement si la parité échoue).
- Détecteur principal : seuil simple sur score désaisonnalisé
  (D8 de l'étude VEX-004) ; CUSUM relégué au journal comparatif.
- Paramètres : les valeurs de l'étude deviennent les défauts v1
  (étiquetées « non optimisées ») ; les paramètres sans source
  sont « à calibrer » avec une procédure de plateau écrite —
  aucun seuil inventé n'est présenté comme découvert.
- Direction : module optionnel désactivé par défaut ; Gemini :
  interface future seulement, moteur intégralement autonome.
- Le créneau 21h-23h est un paramètre d'observation désactivable,
  pas un veto universel (fuseau non confirmé).
VERDICT : **READY_FOR_IMPLEMENTATION** — un développeur peut
construire VEX v1 (instrument de mesure journalisé) sans avoir à
deviner les calculs, les états, les erreurs ni les protections.
Ce verdict n'autorise ni le trading, ni une prétention
d'exploitation : les limitations L1-L9 restent opposables, et les
phases du plan (notamment le forward de mesure FTMO) précèdent
toute discussion d'usage décisionnel. La décision de lancer la
phase 1 appartient au fondateur.
