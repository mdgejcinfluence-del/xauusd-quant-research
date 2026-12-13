# META ALPHA FTMO V1 — correction compilation C01

**Référence auditée :** commit `ddb30e45` (source d'origine).  
**Verdict C01 dans cet environnement :** `INCLUDE_AUDIT=PASS`; `COMPILED=BLOCKED` (MetaEditor Windows indisponible ici). Aucun `.ex5` n'est fourni ni revendiqué.

## Cause établie par inspection

Au commit de référence, `Include/Core/Types.mqh` existe bien et contient les énumérations, structures et contrats utilisés par les modules. Le fichier principal inclut déjà le chemin demandé, sans suppression ni remplacement :

```mql5
#include "Include\Core\Types.mqh"
```

L'arborescence du commit place réellement le fichier ici :

```text
MQL5/Experts/META_ALPHA/META_ALPHA_FTMO.mq5
MQL5/Experts/META_ALPHA/Include/Core/Types.mqh
```

Le message de MetaEditor `Experts\Include\Core\Types.mqh` (sans le segment `META_ALPHA`) indique qu'il a cherché sous `MQL5/Experts/Include`, et non sous `MQL5/Experts/META_ALPHA/Include`. Cela correspond à un fichier principal compilé depuis le mauvais emplacement / une arborescence aplatie ou une copie partielle. Ce n'est pas une preuve que `Types.mqh` manque au commit `ddb30e45`. La cause est donc l'installation ou le fichier source effectivement ouvert dans MetaEditor, pas un chemin erroné dans le fichier principal livré.

Ne créez pas `MQL5/Experts/Include` comme contournement et ne copiez pas le seul `.mq5`. Réinstallez le dossier `META_ALPHA` complet en conservant exactement l'arborescence ci-dessous, puis ouvrez le fichier principal à son emplacement attendu. Dans MetaEditor, vérifiez **Fichier > Ouvrir** et le chemin complet de l'onglet.

## Audit du paquet

- Fichier principal : 1, présent.
- Modules `.mqh` : 8/8 présents et non vides.
- Directives d'inclusion : 17 examinées. Les inclusions locales relatives se résolvent toutes vers des fichiers présents; l'unique inclusion système est `<Trade\Trade.mqh>` (bibliothèque MT5 standard).
- Les huit en-têtes disposent déjà de gardes `#ifndef/#define`.
- `Types.mqh` est inclus directement par le principal et indirectement par plusieurs modules; ses gardes empêchent la redéclaration lors d'inclusions répétées.
- Aucun déplacement des modules, aucune déclaration fictive, aucune fonction de trading ou de sécurité supprimée.

## Arborescence MQL5 attendue

```text
MQL5/
└── Experts/
    └── META_ALPHA/
        ├── META_ALPHA_FTMO.mq5
        ├── Include/
        │   ├── Account/AccountEnv.mqh
        │   ├── Core/Logger.mqh
        │   ├── Core/Types.mqh
        │   ├── Dashboard/Dashboard.mqh
        │   ├── Execution/Execution.mqh
        │   ├── Gemini/GeminiGate.mqh
        │   ├── Indicators/Engines.mqh
        │   └── Risk/RiskManager.mqh
        ├── Tools/KeyManager/KeyManager.cs
        └── config/META_ALPHA_demo_sans_secret.set
```

## Procédure de réinstallation et compilation Windows

1. Dans MT5, choisir **Fichier > Ouvrir le dossier des données**. Dans `MQL5/Experts`, remplacer uniquement l'ancien dossier `META_ALPHA` par le dossier complet `META_ALPHA` du paquet, sans aplatir son contenu.
2. Vérifier dans l'Explorateur que les deux chemins exacts existent :
   - `…\MQL5\Experts\META_ALPHA\META_ALPHA_FTMO.mq5`
   - `…\MQL5\Experts\META_ALPHA\Include\Core\Types.mqh`
3. Depuis ce dossier, ouvrir `META_ALPHA_FTMO.mq5` dans MetaEditor. Si MetaEditor signale encore `Experts\Include\Core\Types.mqh`, relever le chemin absolu du fichier affiché par **Fichier > Ouvrir** : le mauvais fichier ou la mauvaise copie est encore ouvert.
4. Lancer F7 et sauvegarder l'intégralité du journal MetaEditor (messages, total erreurs/avertissements et chemin de compilation). Reprendre toutes les erreurs réelles jusqu'à leur résolution.

## Non-régression et limite de vérification

L'audit de source confirme que les composants demandés restent dans le code : adaptation du capital et refus si inconnu, détection du symbole, `OrderCalcProfit`, contrôle des coûts implémenté, Risk Manager FTMO 2-Step et limites, porte Gemini qui refuse en cas de panne, `OrderCheck`, retcodes, mode OBSERVATION par défaut, absence d'armement réel automatique, verrous Global Variables persistés et détection des positions étrangères. Cet audit statique ne prouve ni le comportement d'exécution ni la compilation MQL5.

**Journal MetaEditor / nombre d'erreurs-avertissements :** indisponible dans le sandbox; compilation Windows à effectuer. **Statut final de C01 :** non terminé tant que cette compilation n'a pas fourni `0 errors, 0 warnings`.
