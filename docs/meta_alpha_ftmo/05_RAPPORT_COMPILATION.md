# Rapport de compilation

**STATUT : BLOCKED.** Le sandbox Linux ne contient ni MetaEditor ni Wine. Aucune compilation MQL5 réelle, aucun `.ex5`, aucun journal MetaEditor final et aucun nombre d'erreurs/avertissements après C01 ne sont disponibles. Aucun binaire n'est fabriqué ni revendiqué.

Contrôles locaux : audit statique des chemins/include guards et des marqueurs de sécurité, ainsi que 4 tests Python de paquet (PASS). Ces contrôles ne remplacent pas le compilateur MQL5.

La capture reçue avant correction montrait `file 'Experts\Include\Core\Types.mqh' not found`, `1 errors, 0 warnings`. C01 déplace les modules personnalisés vers `MQL5/Include/META_ALPHA/` et emploie les inclusions standard entre chevrons `<META_ALPHA\...>` afin que leur résolution parte de `MQL5/Include`, pas du chemin relatif de l'EA. Voir `08_CORRECTION_C01.md` et le guide d'installation révisé.

Action Windows requise : copier les deux dossiers (`Experts/META_ALPHA` et `Include/META_ALPHA`) dans le dossier de données MT5, ouvrir le principal depuis ce terminal, lancer F7, conserver le journal complet et corriger toute erreur réelle. `COMPILED=PASS` uniquement après zéro erreur et zéro avertissement non résolu. Ensuite démarrer en OBSERVATION sur démo.
