# MISSION 008 — Audit du fonctionnement réel d'ARENA et boucle d'agent

## Capacités vérifiées dans cet environnement (constats, pas promesses)
- **Pendant une intervention**, l'agent enchaîne réellement les opérations :
  cette intervention l'a démontré (voir §Démonstration) — plusieurs cycles
  scientifiques successifs, décisions conditionnées aux résultats, corrections
  d'erreurs, sans aucun message humain intermédiaire.
- **Entre interventions**, aucun processus agent ne persiste : les processus
  d'arrière-plan du sandbox sont liés à la session ; les workflows GitHub et
  Kaggle, eux, continuent sans l'agent (c'est leur rôle, prouvé).
- **Aucun mécanisme pris en charge ne permet à un workflow terminé de
  réveiller l'agent ARENA** : pas de webhook entrant vers une session, pas
  d'API d'invocation de l'agent dans les permissions actuelles ; les poussees
  du bot GitHub ne déclenchent même pas d'autres workflows. Prétendre le
  contraire serait fabriquer une capacité.
- La reprise de contexte entre interventions est réelle et vérifiée :
  registre chaîné (seq), état des missions committé, journal d'activité —
  une nouvelle intervention retrouve l'état exact et continue (c'est ainsi
  que les missions 002→008 se sont enchaînées).
- L'activité reste observable après actualisation via le journal persistant
  et la page LIVE (mission 007) ; fermer l'onglet n'arrête ni GitHub ni Kaggle.

## Ce qui manque pour une session agent littéralement continue
Une orchestration externe capable d'**invoquer l'agent ARENA lui-même**
(identité et capacités autorisées) à la fin d'un workflow — par exemple une
API ARENA officielle avec clé et plafond écrits du fondateur. Statut :
**BLOQUÉ PAR AUTORISATION** (aucune clé demandée ni manipulée). À défaut,
la continuité réelle actuelle = boucle d'agent par intervention + cycles
GitHub/Kaggle autonomes entre interventions + état persistant intégral.

## Démonstration exécutée dans cette intervention (sans message humain)
1. GO-LIVE-003 (run `46147200383`) : réversion longue — toutes géométries
   négatives dans les deux segments → **décision de l'agent : famille close**.
2. GO-LIVE-004 (runs `46147678680`, `46148134886`) : famille horaire choisie
   automatiquement ; incident réel (CSV non committé par un chemin erroné)
   détecté, corrigé, campagne relancée → **aucune heure candidate** au
   critère gelé (médianes ≤ 0,55 bp, signes instables).
3. Recovery et cycles d'état relancés en parallèle ; journal d'activité
   alimenté en direct par chaque campagne (événements horodatés).

Conclusion honnête : la boucle « examiner → exécuter → récupérer → analyser
→ décider → exécuter » est réelle et démontrée à l'échelle d'une
intervention, et la continuité inter-interventions est assurée par l'état
persistant. La session agent perpétuelle, elle, n'existe pas dans les
capacités actuelles et n'est pas simulée.
