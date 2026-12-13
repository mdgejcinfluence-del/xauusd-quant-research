# META ALPHA FTMO V1 — correction compilation C01

**Référence auditée :** commit source `ddb30e45`, puis capture réelle de MetaEditor fournie par l'utilisateur.  
**Statut :** `INCLUDE_AUDIT=PASS`; `COMPILED=BLOCKED` tant qu'un F7 réel sous Windows n'a pas été vérifié. Aucun `.ex5` n'est fourni ni revendiqué.

## Constat établi par la capture et le dépôt

Le dépôt contient bien `Types.mqh` et ses déclarations réelles. La capture montre que MetaEditor résout l'inclusion fautive vers `Experts\Include\Core\Types.mqh`. Le paquet initial, lui, plaçait le module sous `Experts\META_ALPHA\Include\Core\Types.mqh` et l'appelait avec un chemin entre guillemets. Le fichier n'était donc pas manquant dans Git; l'organisation du paquet ne correspondait pas au chemin de recherche observé par le compilateur.

La correction C01 choisit l'emplacement standard partagé de MQL5 : les huit modules personnalisés sont maintenant sous `MQL5/Include/META_ALPHA/`, et le principal ainsi que les inclusions internes utilisent `#include <META_ALPHA\...>`. Les inclusions avec chevrons sont résolues depuis le répertoire standard `MQL5/Include`, sans dépendre du dossier courant de l'EA. La directive n'a pas été supprimée; aucune structure fictive ou fonction de trading/sécurité n'a été ajoutée ou retirée. Les gardes `#ifndef/#define` existantes sont conservées.

## Arborescence MQL5 corrigée

```text
MQL5/
├── Experts/
│   └── META_ALPHA/
│       ├── META_ALPHA_FTMO.mq5
│       ├── Tools/KeyManager/KeyManager.cs
│       └── config/META_ALPHA_demo_sans_secret.set
└── Include/
    └── META_ALPHA/
        ├── Account/AccountEnv.mqh
        ├── Core/Logger.mqh
        ├── Core/Types.mqh
        ├── Dashboard/Dashboard.mqh
        ├── Execution/Execution.mqh
        ├── Gemini/GeminiGate.mqh
        ├── Indicators/Engines.mqh
        └── Risk/RiskManager.mqh
```

## Audit de toutes les dépendances locales

- 1 fichier principal et 8/8 modules `.mqh` présents, non vides.
- 17 directives d'inclusion examinées : huit inclusions personnalisées du principal, neuf internes aux headers. Toutes les inclusions `META_ALPHA\...` se résolvent sous `MQL5/Include/META_ALPHA`; `<Trade\Trade.mqh>` reste l'inclusion de bibliothèque standard MT5.
- Les huit headers ont des gardes d'inclusion cohérentes. Les structures communes sont dans `Core/Types.mqh`.
- Audit statique de non-régression : capital/symbole, `OrderCalcProfit`, coûts, Risk Manager FTMO 2-Step, limites, porte Gemini fermée en panne, `OrderCheck`, retcodes, OBSERVATION par défaut, LIVE non armé automatiquement, verrous persistés et positions étrangères restent présents.
- Tests de paquet Python : 4 PASS. Ce sont des contrôles de fichiers/chemins et de marqueurs source, pas une compilation MQL5 ni une preuve d'exécution.

## Installation et compilation sous Windows

1. Dans MT5, **Fichier > Ouvrir le dossier des données**.
2. Copier `MQL5/Experts/META_ALPHA/` du paquet dans `<données>/MQL5/Experts/`.
3. Copier séparément `MQL5/Include/META_ALPHA/` dans `<données>/MQL5/Include/`.
4. Vérifier notamment `<données>/MQL5/Include/META_ALPHA/Core/Types.mqh` et ouvrir `<données>/MQL5/Experts/META_ALPHA/META_ALPHA_FTMO.mq5` dans MetaEditor.
5. Lancer F7 et conserver l'intégralité du journal. Si `Experts\Include\Core\Types.mqh` apparaît encore, l'ancien fichier ou l'ancien paquet est probablement encore ouvert; fermer les anciens onglets, vérifier les deux emplacements et réouvrir le principal depuis le dossier de données MT5.
6. Corriger toute erreur réelle puis recompiler. Démarrage ultérieur en OBSERVATION seulement.

**Résultat de compilation réel :** aucun dans cet environnement. Le sandbox n'a ni MetaEditor ni Wine; le journal, le nombre d'erreurs/avertissements après la correction, et le `.ex5` restent à fournir depuis Windows. La capture reçue montrait avant la correction `1 error, 0 warnings`; elle ne prouve pas le résultat après changement.
