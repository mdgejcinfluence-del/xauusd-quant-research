# AUDIT INITIAL VEX-006 (avant codage)
Branche arena/afe12737-xauusd-quant-research, HEAD vérifié 784d6259
(VEX-005), registre 781 valide, 14 livrables VEX-005 présents et
relus (architecture, spec mathématique, contrats, machine à états,
schéma JSON, configuration, exécution, incertitude, erreurs,
tests, plan, limitations). Aucune contradiction bloquante trouvée.
Une tension identifiée d'emblée et traitée pendant la phase :
le protocole VEX-004 décrivait un profil saisonnier sur 60 jours
alors que le script d'étude utilisait l'historique de créneau non
borné en jours ; l'implémentation suit la SPÉCIFICATION (60 jours)
et la divergence est documentée (VEX006_LIMITATIONS), pas cachée.
Organisation du dépôt : packages Python à la racine + tests/ pytest ;
le moteur est placé dans VEX006/vex/ (stdlib uniquement, choix
délibéré pour la future parité MQL5), tests dans VEX006/tests/.
