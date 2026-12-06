# ER003_EVENT_SAMPLE — construction de l'échantillon (Phase 2)
Calendrier gelé : 68 événements (34 NFP + 34 CPI, sha256 a80c5ed3…). Application uniforme des règles préenregistrées (digestion 15 min identique pour tous ; seuil d'impulsion = 1,5 × médiane des |variations 15 min| à la même heure UTC sur les jours ouvrés précédents disponibles ; exclusion si >20 % de minutes figées dans [publication, +30 min] ; fenêtre complète [+15, +120] exigée) :
- Événements retenus avec impulsion qualifiante : **31** (NFP 13, CPI 18).
- Sans impulsion qualifiante (classe « non-réaction », comptée, non tradée) : 13.
- Exclus pour minutes figées : 4 (NFP 2021-04-02, 2023-04-07, 2023-05-05, 2026-04-03).
- Exclus pour fenêtre incomplète dans le corpus : 15 — cause identifiée : les fichiers mensuels contiennent des JOURS ENTIERS ABSENTS à l'intérieur des mois (ex. janvier 2023 : 28 jours présents sur 31) ; aucun événement n'a été re-daté ni « réparé ».
- Exclus faute d'historique de référence suffisant (début de corpus) : 5.
Seuil préenregistré (amendement v1.1) : n < 40 ⇒ STATISTICAL_POWER_INSUFFICIENT. Avec 31 événements, ce seuil est franchi : les résultats chiffrés ci-dessous sont rapportés à titre descriptif et d'audit, sans interprétation confirmative.
