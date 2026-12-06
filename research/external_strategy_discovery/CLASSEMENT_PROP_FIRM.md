# CLASSEMENT — stratégies compatibles prop firm (correction 2026-12-05)
EXT-008 (funding crypto) : **SUSPENDUE** (marché hors périmètre des
programmes ciblés ; ne pas poursuivre l'acquisition en priorité).
Marchés du périmètre : Forex, XAUUSD, indices CFD, futures d'indices
(autorisation à vérifier firme par firme : CFD et futures ne sont
pas les mêmes programmes ; EA, news, overnight et swaps à vérifier
sur les pages officielles — toujours pas fait pour une firme choisie).

## A. Reproductibles et candidates à validation
**Aucune.** C'est le résultat, pas un oubli : parmi les stratégies
publiées inspectées sur les marchés du périmètre, aucune ne réunit
(code complet + paramètres + données accessibles + résultats
annoncés crédibles + mécanisme nouveau). Classer une stratégie en A
sans ces éléments serait exactement la fabrication interdite.

## B. Intéressantes, données supplémentaires requises
| Candidate | Mécanisme | Ce qui manque | Test indépendant envisageable (APRÈS préenregistrement) |
|---|---|---|---|
| EXT-013/014 Volume Profile (retour à la valeur, profil de la veille, stops LVN) | Auction market theory : le prix revient vers les zones de fort volume ; les stops sur zones de faible volume sont structurels | Vrai volume d'échange : futures (Databento/CME) ou validation que le tick volume CFD suit le volume réel ; des ANNÉES de données (l'auteur n'a que 60 jours, sans coûts, variante choisie parmi 5) | Sur futures NQ/ES ou, à défaut, USTECH en tick volume déclaré comme proxy : expectancy nette, PF, Sharpe, DD, perte jour max, stabilité par année, coûts 2/6 bp, puis simulation de challenge (§ objectif) seulement si l'avantage survit |
| EXT-011 (rappel) Méthode meta-labeling | Filtrer des signaux primaires par un méta-modèle | Données futures + un signal primaire déjà positif (le filtre ne crée pas l'avantage) | Méthode à appliquer plus tard, pas une stratégie |

## C. Non reproductibles (en l'état)
EXT-015 ExpertAdvisory (moteur sans stratégie désignée ni résultats
audités), EXT-011 pour ses RÉSULTATS (Sharpe 7,28 non rejouable :
données payantes, seuils rétrospectifs), EXT-003 comme « stratégie »
(c'est un moteur).

## D. Déjà réfutées ou doublons (chez META ALPHA)
EXT-016 croisements EMA XAUUSD (famille MA-058→071 fermée),
EXT-006/007 indicateurs classiques et breakouts de session type
ORB/Londres (ORB-125 close et archivée ; R123 rejetés), EXT-009
paires (CLASSIQUES-123), grids/martingales (hors périmètre de
recherche, piste fermée au rapport final).

## Objectif +15 % en 2-3 mois : ce que les chiffres imposent
Atteindre +15 % en ~63 jours de bourse exige un Sharpe annualisé
d'environ 2,2 à taille constante (déjà calculé au projet) : aucune
candidate inspectée ne documente quoi que ce soit d'approchant de
façon vérifiable. La probabilité qu'une des candidates B y arrive
sans levier qui viole la perte journalière est faible ; elle se
mesurera (simulation de challenge avec les règles exactes de la
firme, perte journalière intrajournalière incluse) UNIQUEMENT si
l'avantage net hors échantillon est d'abord démontré. Chercher
d'abord l'avantage, ensuite la compatibilité — pas l'inverse.

## Tests indépendants effectués dans cette correction
Inspection de code (4 nouveaux dépôts clonés et lus), aucun code
externe exécuté, aucun backtest lancé : la seule famille nouvelle
(Volume Profile) exige des données de volume que le projet n'a pas
encore validées. Lancer son backtest sur du tick volume CFD sans
cette validation produirait un chiffre non interprétable.
Prochaine action concrète (si go) : préenregistrer au registre une
ÉTUDE DE DONNÉES (pas de stratégie) : le tick volume USTECH
Dukascopy suit-il le volume réel des futures Nasdaq (corrélation
des profils journaliers) ? Sans réponse positive, EXT-013/014
restent en B indéfiniment.
