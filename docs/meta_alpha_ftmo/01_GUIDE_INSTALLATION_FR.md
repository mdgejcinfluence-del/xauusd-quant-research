# Guide d'installation — META ALPHA FTMO (français)

**Prérequis :** MetaTrader 5 sous Windows (poste ou VPS Windows); un compte démo recommandé pour commencer. La clé Gemini est facultative pour l'installation et ne doit pas être partagée.

## Installation — deux emplacements MT5 requis

1. Dans MT5, choisir **Fichier > Ouvrir le dossier des données**. Il s'agit de la racine des données du terminal, pas du dossier d'installation du programme.
2. Depuis le paquet, copier le dossier complet `MQL5/Experts/META_ALPHA/` dans `<dossier-données>/MQL5/Experts/`.
3. Copier également le dossier complet `MQL5/Include/META_ALPHA/` dans `<dossier-données>/MQL5/Include/`. Ne pas mettre les modules dans `Experts/Include` et ne pas aplatir les dossiers.
4. Vérifier ces deux chemins exacts :
   - `<dossier-données>/MQL5/Experts/META_ALPHA/META_ALPHA_FTMO.mq5`
   - `<dossier-données>/MQL5/Include/META_ALPHA/Core/Types.mqh`
5. Dans MetaEditor, ouvrir le principal depuis ce dossier de données du terminal. Ses modules personnalisés utilisent maintenant `#include <META_ALPHA\...>` : MetaEditor les résout depuis le dossier standard `MQL5/Include`, indépendamment de l'emplacement relatif de l'EA. La bibliothèque `<Trade\Trade.mqh>` est fournie par MT5.
6. Compiler avec **F7** et enregistrer tous les messages ainsi que le nombre d'erreurs/avertissements. Aucun `.ex5` précompilé n'est inclus.
7. Si le journal cherche encore `Experts\Include\Core\Types.mqh`, l'ancien source ou une ancienne arborescence est encore ouvert : fermez les onglets, vérifiez les deux chemins ci-dessus, puis ouvrez le fichier principal depuis le dossier de données du terminal.
8. Après compilation sans erreur, dans le Navigateur MT5, clic droit sur Expert Advisors > **Actualiser**. Démarrer uniquement en mode **OBSERVATION** sur un symbole or/USD reconnu. Tout capital ou symbole critique inconnu maintient le robot désarmé.

Si vous comptez utiliser Gemini, autoriser dans **Outils > Options > Expert Advisors** l'URL `https://generativelanguage.googleapis.com`. Sans clé/réponse valide, les propositions concernées sont refusées.

Voir `08_CORRECTION_C01.md` pour l'explication de l'erreur observée et l'audit des dépendances. MetaEditor n'est pas disponible dans le sandbox Linux : la compilation réelle sous Windows reste à effectuer et aucun `.ex5` n'est revendiqué.
