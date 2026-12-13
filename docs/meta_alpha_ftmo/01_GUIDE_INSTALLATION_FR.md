# Guide d'installation — META ALPHA FTMO (français)

**Prérequis :** MetaTrader 5 sous Windows (poste ou VPS Windows); un compte démo recommandé pour commencer. La clé Gemini est facultative pour l'installation et ne doit pas être partagée.

## Installation avec l'arborescence complète

1. Dans MT5, choisir **Fichier > Ouvrir le dossier des données**. Ouvrir `MQL5/Experts/`.
2. Depuis le paquet, copier **le dossier complet** `MQL5/Experts/META_ALPHA/` dans le dossier `MQL5/Experts/` de MT5. Ne copier ni le seul fichier `.mq5`, ni les fichiers individuels; ne pas aplatir le dossier. Le chemin principal attendu est `…/MQL5/Experts/META_ALPHA/META_ALPHA_FTMO.mq5`.
3. Confirmer que `…/MQL5/Experts/META_ALPHA/Include/Core/Types.mqh` existe également. Les includes du principal sont relatifs au dossier `META_ALPHA`; les modules doivent rester dans leur sous-arborescence fournie.
4. Ouvrir **ce** fichier principal depuis le dossier de données MT5 dans MetaEditor. Contrôler le chemin complet de l'onglet et compiler avec **F7**. Si le journal cherche `MQL5/Experts/Include/Core/Types.mqh` (sans `META_ALPHA`), le principal ouvert est mal placé ou ce n'est pas la copie complète attendue. Ne créez pas un `Experts/Include` parallèle comme contournement.
5. Dans le Navigateur MT5, clic droit sur Expert Advisors > **Actualiser**. Après compilation, vérifier le journal et le nombre d'erreurs/avertissements. Aucun `.ex5` précompilé n'est inclus dans ce paquet.
6. Si vous comptez utiliser Gemini, autoriser dans **Outils > Options > Expert Advisors** l'URL `https://generativelanguage.googleapis.com`. Sans clé/réponse valide, les propositions concernées sont refusées.
7. Démarrer en mode **OBSERVATION** sur un graphique or/USD reconnu. Le symbole doit être confirmé; le capital initial doit être déterminable. Toute donnée critique inconnue maintient le robot désarmé.

La compilation MetaEditor n'a pas pu être exécutée dans le sandbox Linux. Voir `05_RAPPORT_COMPILATION.md` et `08_CORRECTION_C01.md`; la compilation réelle sous Windows reste obligatoire avant toute utilisation.
