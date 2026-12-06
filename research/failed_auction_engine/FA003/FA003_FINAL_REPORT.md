# FA003_FINAL_REPORT — Failed Auction Engine, recherche approfondie et préparation de conception
Mission documentaire uniquement : aucun backtest, aucun test de
multiplicité consommé (compteur inchangé à 133), FA-001/FA-002/VEX
intacts, aucun code. Relecture des originaux effectuée (CRITICAL_REVIEW).
## Ce que FA-003 établit
1. Le négatif de FA-002 est précis, pas général : il condamne la
   confirmation par réintégration seule (non discriminante face aux
   franchissements acceptés, invalidation 50,8 %) et le fade
   systématique qui s'ensuit sur XAUUSD M5 à 120 minutes. Il ne
   mesure ni l'acceptation temporelle, absente de la définition
   primaire, ni les horizons de jours de la version Barros.
2. « Failed Auction » est une famille, pas une hypothèse : sur les
   sept méthodes comparées, deux seulement sont à la fois
   différenciées de FA-002, faisables sur nos données (prix+TPO ex
   ante) et jamais mesurées : l'acceptation échouée (M3) et la
   revisite multi-jours (M2b). L'order flow, plus probant en théorie,
   est infaisable sur un flux CFD sans carnet — l'écrire noir sur
   blanc fait partie du résultat.
3. L'architecture conceptuelle préparatoire (10 composants) est
   dessinée autour du composant qui manquait : Acceptance Monitoring
   (le temps de construction au-delà du niveau), avec niveaux
   strictement ex ante, disponibilité à la dernière condition, et
   journalisation patron VEX. Aucun seuil n'y est figé.
## Pourquoi pas READY_FOR_TECHNICAL_DESIGN
La conception technique complète exigerait de figer des fenêtres
(acceptation, revisite, réfraction) dont aucune mesure ne justifie
encore les ordres de grandeur, pour un phénomène dont la valeur de
sélection reste entièrement à établir — et dont le socle publié
spécifique est praticien (B/C). Concevoir maintenant reproduirait,
avec de meilleurs dessins, l'erreur que le parcours VEX a évitée :
chez VEX, l'étude d'événements (VEX-004) a PRÉCÉDÉ la conception
(VEX-005). Le même ordre s'impose ici, et FA-002 n'y fait pas
exception : il a testé une autre définition.
## VERDICT : RESEARCH_REQUIRES_FURTHER_WORK
Travail requis, borné et falsifiable (pas une recherche infinie) :
une étude d'événements préenregistrée unique — primaire M3
(acceptation temporelle), secondaire déclarée M2b (revisite
multi-jours), témoins « acceptés » hérités de FA-002 comme contrôle,
critère de discrimination figé (si M3 ne discrimine pas mieux que
la réintégration seule, la famille Failed Auction se ferme
définitivement, M7 comprise sauf préenregistrement séparé motivé),
stabilité par année, coûts bid/ask mesurés, compteur consommé avant
calcul. Si et seulement si cette étude survit : conception
technique (FA-004 éventuelle, sur décision du fondateur), puis le
parcours VEX (Python, tests, parité) pourra être envisagé.
Aucune rentabilité n'est ni démontrée ni promise à ce stade.
profitable_edge = False. Ne pas commencer FA-004 automatiquement.
