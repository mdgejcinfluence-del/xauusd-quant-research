# Guide de depannage
`CONFIGURATION INCOMPLETE - capital initial inconnu`: l'historique ne permet pas d'etablir le capital (plusieurs depots ou aucun). Renseignez InpInitialCapitalManual apres verification sur votre espace FTMO.
`Symbole non confirme`: le symbole choisi n'est pas reconnu comme or contre USD (base/description/devise de profit). Choisissez le symbole or de votre broker (souvent XAUUSD ou XAUUSD suivi d'un suffixe).
`Calendrier economique non verifiable`: MT5 n'a pas retourne le calendrier; le robot refuse prudemment. Verifiez la connexion et l'onglet Calendrier du terminal.
`WebRequest echoue`: ajoutez l'URL Gemini dans Outils > Options > Expert Advisors et verifiez que le modele configure accepte generateContent.
`Volume impossible`: le lot minimum du broker imposerait un risque superieur a 0,25 % avec le stop structurel calcule. Le robot refuse: c'est le comportement prevu, pas un bug.
`GEMINI A REFUSE OU INDISPONIBLE`: aucune cle, quota, delai depasse ou reponse illisible = aucun ordre. Verifiez la cle et le nombre d'appels du jour au tableau de bord.
Aucun trade pendant plusieurs jours: comportement possible et assume (selectivite). Consultez les raisons de refus au journal avant de conclure a un dysfonctionnement.
