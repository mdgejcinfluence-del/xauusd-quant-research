# Guide d'installation — META ALPHA FTMO (francais)
Prerequis: MetaTrader 5 (Windows ou VPS Windows), un compte (demo recommande pour commencer), une cle API Gemini (Google AI Studio, niveau gratuit) si vous voulez activer le controle Gemini.
1. Ouvrez MT5, puis Fichier > Ouvrir le dossier des donnees. Copiez le dossier `MQL5/Experts/META_ALPHA/` (livre dans ce depot) dans `MQL5/Experts/`.
2. Dans le Navigateur MT5, clic droit sur Expert Advisors > Actualiser. Ouvrez `META_ALPHA_FTMO.mq5` dans MetaEditor et compilez (F7), ou utilisez le fichier .ex5 s'il a ete produit lors d'une compilation validee (voir le rapport de compilation: dans l'environnement de developpement actuel, la compilation MetaEditor n'a pas pu etre executee — elle doit etre faite sur votre poste Windows).
3. Autorisez l'URL Gemini: Outils > Options > Expert Advisors > cocher "Autoriser WebRequest pour les URL suivantes" et ajouter `https://generativelanguage.googleapis.com`.
4. Glissez l'EA sur un graphique XAUUSD (le symbole peut avoir un suffixe, le robot verifie qu'il s'agit bien d'or/USD).
5. Parametres: laissez le mode OBSERVATION, renseignez le capital initial du challenge UNIQUEMENT si le robot ne peut pas le determiner (il reste desarme sinon), collez votre cle Gemini dans le champ dedie (elle n'est jamais ecrite dans les journaux), verifiez la phase FTMO.
6. Le tableau de bord affiche le statut. `CONFIGURATION INCOMPLETE` signifie qu'une information indispensable manque: ne forcez rien.
Aucune etape ne demande de modifier du code.
