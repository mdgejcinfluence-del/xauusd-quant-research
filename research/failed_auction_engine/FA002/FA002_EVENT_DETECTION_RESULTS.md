# FA002_EVENT_DETECTION_RESULTS — détection causale (protocole figé, test n°131)
Exécution : `scripts/fa002_event_study.py` sur 239 328 barres M5
(1 196 640 M1), 831 jours, 830 avec niveaux de veille valides.
Reproductibilité : deux exécutions complètes → hash CSV identique
(FA-A `684ee7cb…`, voir résumé). Anti-fuite : troncation **200/200**
événements reproduits à l'identique ; assertion niveaux ex ante PASS.
## FA-A (primaire)
- Candidats : 4663 sweeps ; **confirmés 1498** ;
  faux départs 3165 ; taux de confirmation 0.321.
- Répartition : DEV 993, VAL 147, OOS 358 confirmés (mesurés à tous horizons utiles).
- Délai de réintégration médian OOS : 2 barres M5 (10 min) après le sweep.
- Excursion médiane au-delà du niveau (OOS) : 9,10 bp — le sweep est réel,
  pas un artefact d'un tick.
## FA-B (secondaire, descriptive)
Confirmés 2123 — plus fréquente que FA-A, comme attendu
(niveau intra-journalier plus proche). Aucun poids de verdict propre.
## Témoins (franchissements acceptés)
3165 franchissements acceptés mesurés à l'identique.
Conclusion de détection : le phénomène est **présent, fréquent et
détectable causalement** (Q1 satisfait : 358 ≥ 100 en OOS). Cela ne dit
encore rien du mouvement exploitable — voir le document suivant.
