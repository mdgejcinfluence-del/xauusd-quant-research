# AUDIT DU MODULE 8 (PERSISTANCE) CONTRE VEX-005
Implémenté en VEX-006 : âge de l'épisode, amplitude réalisée suivie
en continu, maturité par reflux d'efficacité. MANQUANT relevé par
l'audit : (a) la constante 0,35 du reflux était CODÉE EN DUR
(contradiction avec la spécification de configuration) ; (b) le
critère de maturité par percentile d'amplitude (spec §6) n'était
pas implémenté (paramètre maturity_amplitude_pct inutilisé) ;
(c) amplitude_percentile toujours null dans les événements.
Corrections appliquées dans VEX-007 (VEX007_CORRECTIONS) :
0,35 devient cfg.efficiency_reflux_ratio (TO_CALIBRATE) ; le
percentile d'amplitude est calculé contre les amplitudes des
épisodes EXPANSION clos (≥ 5 épisodes requis, sinon null déclaré) ;
les deux critères de maturité de la spec sont désormais actifs ;
l'événement journalise past_episodes_n et la médiane des amplitudes
passées. Reste partiel et assumé : à l'instant d'entrée en
EXPANSION, l'amplitude de l'épisode courant est naissante — son
percentile n'a de sens qu'en cours d'épisode (suivi interne),
l'événement d'entrée conserve donc la référence aux épisodes passés
plutôt qu'un percentile instantané trompeur.
Conséquence pour le portage : le module 8 est traduisible
fidèlement (deux critères, un historique borné d'amplitudes).
