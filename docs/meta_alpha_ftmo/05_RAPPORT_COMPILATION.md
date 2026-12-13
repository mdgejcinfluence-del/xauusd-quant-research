# Rapport de compilation

**STATUT : COMPILE_FAILED / non validé.** Le dernier journal Windows fourni avant C02 affiche `24 errors, 6 warnings`. Les corrections racines ont été appliquées dans la source, mais MetaEditor n'est pas installé dans le sandbox Linux : aucun journal post-correction et aucun `.ex5` n'existent. Ne pas présenter la compilation comme réussie.

Corrections C01 : headers partagés déplacés vers `MQL5/Include/META_ALPHA` et inclusions MQL5 standard. Corrections C02 : champ calendrier corrigé de `MqlCalendarValue.datetime` en `.time`; sélection de remplissage des ordres selon les modes du symbole et `SYMBOL_TRADE_EXEMODE`; refus si mode non compatible. Les méthodes `CountMaPositions`, `HasForeignPositions` et `Send` étaient bien définies dans `MA_ExecutionEngine`; les erreurs du principal semblent des cascades de l'échec d'analyse de `Execution.mqh`, à confirmer par compilation.

Les tests locaux sont statiques et ne remplacent pas MetaEditor. Voir `09_CORRECTION_C02.md` pour les causes, les changements et les avertissements non encore vérifiés.

Action Windows requise : installer les deux arborescences du paquet, ouvrir le principal depuis le dossier de données actif, lancer F7, conserver le journal complet et corriger toute erreur ou avertissement restant. `COMPILED=PASS` uniquement après une compilation réelle à **0 error, 0 warning**. Ensuite démarrage en OBSERVATION uniquement; aucun ordre réel.
