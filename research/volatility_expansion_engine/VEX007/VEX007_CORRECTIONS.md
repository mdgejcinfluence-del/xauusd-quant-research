# CORRECTIONS APPLIQUÉES (justifiées, avec non-régression)
C1. Constante 0,35 codée en dur → cfg.efficiency_reflux_ratio
    (TO_CALIBRATE). Justification : contradiction avec la
    spécification de configuration VEX-005 (aucune valeur cachée).
    Test : test_efficiency_ratio_is_config_not_hardcoded.
C2. Critère de maturité par percentile d'amplitude (spec §6)
    implémenté contre les amplitudes des épisodes clos (≥5),
    en plus du reflux d'efficacité. Test : maturité sur expansion
    prolongée + relecture réelle inchangée en structure.
C3. Diagnostics d'événement enrichis : past_episodes_n et médiane
    des amplitudes passées (le percentile instantané à l'entrée
    reste null, justifié dans l'audit de persistance).
Aucune autre modification. Suite complète relancée : 25/25.
Relecture complète relancée après corrections : la réconciliation
1 049/1 032 est reproduite à l'identique (les corrections touchent
la maturité et les diagnostics, pas la détection).
