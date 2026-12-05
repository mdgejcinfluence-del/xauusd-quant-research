# ORB-125 — EA final (forward DÉMO uniquement)
Règle FIGÉE (`SPEC_ORB_125.json`, registre ORB-125) : range 9h30-9h59
ET, jour sauté si range >1,5 % de l'ouverture, entrée à la clôture de
la 1re barre M1 après 10h00 ET au-delà du range, stop côté opposé
posé chez le broker dès l'entrée, aucune cible, sortie stop ou
15h59 ET, 1 trade/jour. Aucun paramètre de stratégie n'est réglable.
Aucun filtre (le spread >4 bp est journalisé, jamais filtré).
**Scénario de référence du forward : compte démo 5 000 $, base
capital courant** (= convention du backtest Python : rendement
journalier R×0,5 % composé, `eq=(1+jours).cumprod()`).

## 1. Tableau des lots CORRIGÉ (range maximal 1,5 %)
Hypothèses du tableau (le code, lui, lit le contrat réel — §2) :
USTECH ≈ 25 000 points, donc range typique 0,6 % ≈ **150 points**,
range maximal autorisé 1,5 % ≈ **375 points**. Valeur du point
supposée 1 $/point/lot, pas 0,01, lot min 0,01, risque 0,5 %.
Formule : lot = (0,5 % × solde) / (distance en points × valeur du
point par lot), arrondi AU-DESSOUS au pas.

| Solde | Risque $ | Lot à 150 pts (typique) | Risque réel | Lot à 375 pts (range max) | Risque réel | Sauté ? |
|---|---|---|---|---|---|---|
| 500 $ | 2,50 $ | 0,01 (brut 0,0167) | 1,50 $ (0,30 %) | brut 0,0067 | — | **OUI au range max** (et dès que distance >250 pts) |
| 1 000 $ | 5,00 $ | 0,03 (brut 0,0333) | 4,50 $ (0,45 %) | 0,01 (brut 0,0133) | 3,75 $ (0,38 %) | Non |
| 5 000 $ | 25,00 $ | 0,16 (brut 0,1667) | 24,00 $ (0,48 %) | 0,06 (brut 0,0667) | 22,50 $ (0,45 %) | Non |
| 10 000 $ | 50,00 $ | 0,33 (brut 0,3333) | 49,50 $ (0,50 %) | 0,13 (brut 0,1333) | 48,75 $ (0,49 %) | Non |

**Seuil « plus aucun trade sauté »** : il faut lot brut ≥ lot min à
la distance maximale. Distance entrée→stop = largeur du range +
dépassement de la barre de clôture au-delà du range (journalisé par
trade, voir `ecart_distance_vs_range_pct`). En bornant la distance
à 375 points : solde ≥ 375 × 1 $ × 0,01 / 0,005 = **750 $**. Avec un
dépassement portant la distance à 400 points : 800 $. Formule
générale : solde_min = distance_max × valeur_point_par_lot ×
lot_min / risque%. À 5 000 $ (référence), aucun saut dans ces
hypothèses ; les sauts éventuels restent possibles si votre broker a
un lot minimum ou une valeur de point supérieurs — ils seront
journalisés (`TRADE_SAUTE_LOT`), jamais forcés.

## 2. Contrat réel lu par le code (aucune hypothèse dans le calcul)
Au démarrage (`OnInit`), l'EA imprime dans le journal Experts **et**
dans le CSV : Digits, point, tick size, tick value, contract size,
lot min/max/pas, spread actuel, mode de calcul, base de capital,
capital initial de référence, décalage serveur−NY calculé. Si point,
tick size, tick value, contract size ≤0, ou lot min/max/pas
incohérents → **INIT refusé, aucun trading**.
Le lot est calculé par `OrderCalcProfit` (perte réelle d'1 lot entre
entrée et stop selon le contrat du broker), contrôlé par la méthode
tick value/tick size ; un écart >5 % entre les deux est journalisé
(`ECART_CALCUL_LOT`) et c'est OrderCalcProfit qui fait foi.

## 3. Jours fériés US et séances écourtées — ALIGNEMENT VÉRIFIÉ
Vérifié dans le code et les données du backtest (pas supposé) :
- Le backtest Python n'a **aucun calendrier de fériés**. Les barres
  CFD Dukascopy existent les jours fériés US (le CFD cote), et ces
  jours sont **traités comme les autres** : 16 trades du backtest
  tombent un jour férié US (ex. 2022-07-04, Thanksgiving 2022).
- Aucune séance écourtée dans les données : les 1 486 jours RTH ont
  tous des barres jusqu'à 15h59 (le CFD continue après la clôture
  anticipée du cash).
→ **L'EA fait exactement pareil** : aucun calendrier codé. Un jour
sans barres suffisantes (≥25 barres de range) donne mécaniquement
« pas de trade », comme dans le backtest. Si votre broker, lui, est
fermé un férié là où Dukascopy cotait, l'écart apparaîtra dans la
comparaison du Strategy Tester (§6) et sera attribué à la source de
prix, pas à la logique. Le stop reste posé chez le broker dans tous
les cas où un trade est pris.

## 4. Heure : vérification du décalage (procédure exacte)
Défaut : mode AUTO — l'EA calcule New York depuis `TimeGMT()` avec
les heures d'été US codées (2e dim. de mars → 1er dim. de novembre),
plus `InpCorrectionMinutes` réglable (±). Mode MANUEL disponible
(décalages hiver/été en minutes à retrancher à l'heure serveur).
**Vérification sur votre graphique (à faire avant tout forward)** :
1. Ouvrez USTECH en M1 un jour de séance normale, affichez les
   volumes (Ctrl+L).
2. Repérez la barre du premier gros saut de volume de l'ouverture
   américaine : à New York, c'est **9h30**. Notez l'heure SERVEUR
   affichée par MT5 pour cette barre.
3. Décalage réel serveur−NY = heure serveur de cette barre − 9h30.
   Exemple : barre à 16h30 serveur → décalage 7h00 (420 min).
4. Comparez au décalage journalisé par l'EA chaque matin
   (`CONTROLE_HEURE_OK` donne heure serveur, heure NY calculée,
   heure du saut détecté). S'ils diffèrent : réglez
   `InpCorrectionMinutes` (ou le mode manuel) jusqu'à concordance.
5. Refaites la vérification aux semaines de bascule d'heure d'été :
   les US changent le 2e dimanche de mars et le 1er de novembre,
   l'Europe le dernier dimanche de mars et d'octobre — il y a 2-3
   semaines par an où le décalage serveur bouge si votre broker suit
   l'heure européenne. L'auto-contrôle quotidien détecte ces semaines.
**Auto-contrôle (tolérance déclarée dans le code, jamais
silencieuse)** : chaque jour, premier saut de volume (≥4× la médiane
8h00-9h29 ET) attendu à 9h30 ± `InpToleranceHeureMin` (15 min par
défaut, entrée réglable affichée au journal). Incohérence → **aucun
trade ce jour + Alert + ligne CSV** ; reprise automatique le
lendemain si cohérent ; **arrêt total après 3 jours consécutifs
incohérents** (persistant). Attention Strategy Tester : `TimeGMT()`
y est souvent égal à l'heure serveur — la vérification du décalage
se fait sur le compte démo réel, pas dans le testeur.

## 5. Garde-fous (ajoutés, ne changent pas la règle)
Perte journalière (equity vs equity de début de jour ET) ≥2 % du
capital initial → fermeture + aucun trade ce jour. Drawdown depuis
le capital initial ≥4 % → fermeture + arrêt total persistant.
Fermeture 15h59 ET (règle), aucune position de nuit, stop broker dès
l'entrée, 1 trade/jour **persistant** (variables globales du
terminal : jour tradé, arrêt total, capital initial, blocages —
survivent au redémarrage). Reconnexion : aucun ordre hors connexion,
resynchronisation journalisée à la reprise. Pas de martingale, pas
d'ajout, pas de grid. Plafond dur de risque 1 % : refus au démarrage.

## 6. Protocole Strategy Tester (conformité) — procédure exacte
1. MetaEditor : ouvrir `ORB125_EA.mq5`, F7 (compiler), 0 erreur exigée.
2. MT5 → Strategy Tester (Ctrl+R) : Expert = ORB125_EA ; Symbole =
   **USTECH** (nom exact de votre broker, ex. USTECH/USATECH — le
   même que celui du forward) ; Période M1 ; Dates = 3 mois récents
   (ex. les 3 derniers mois complets) ; Modèle = **« Chaque tick
   basé sur des ticks réels »** ; Dépôt initial 5 000, devise du
   compte démo ; Exécution : défaut ; Optimisation : désactivée.
3. Paramètres : défauts du code (risque 0,5, base COURANT, magic
   125001). Notez tout écart dans votre message de retour.
4. Lancer. Puis : onglet « Backtest » → clic droit → exporter le
   rapport ; onglet des transactions (deals) → exporter la liste
   complète des trades (CSV/HTML). Récupérez aussi le fichier
   `ORB125_forward.csv` produit par l'EA (dossier
   MQL5/Files ou Tester/Agent…/MQL5/Files selon le mode, emplacement
   affiché dans le journal du testeur).
5. Renvoyez-moi : liste des trades du testeur + le CSV de l'EA +
   une capture des paramètres. Je comparerai au backtest Python sur
   la même période (je régénérerai les trades Python sur USTECH avec
   la même règle figée) : trades retrouvés/manquants, écart de prix
   d'entrée, écart de R, attribution de chaque écart (source de prix
   Dukascopy vs broker, férié coté d'un côté seulement, lot sauté,
   spread). Si l'EA ne reproduit pas le Python, je corrige le code —
   jamais la règle.

## 7. Journal CSV — modèle
Fichier `ORB125_forward.csv` (séparateur `;`, dossier Files commun).
Colonnes : horodatage_serveur ; evenement (INIT_SPECS /
CONTROLE_HEURE_OK / ENTREE / TRADE_FERME / TRADE_SAUTE_LOT /
JOUR_SAUTE_RANGE_TROP_LARGE / GARDE-FOU…) ; heure_NY ; symbole ;
sens ; entree_theorique (clôture de la barre signal) ;
entree_executee ; slippage_bp ; spread_entree_bp ; spread_sortie_bp ;
swap ; commission ; lot ; risque_pct_reel ; risque_eur_reel ;
distance_stop_points ; largeur_range_points ;
**ecart_distance_vs_range_pct** (écart entrée→stop vs largeur du
range, demandé : c'est l'écart entre le risque réel pris et le 1R du
backtest) ; resultat_R_backtest (1R = largeur du range) ;
resultat_R_distance (1R = distance réelle) ; prix_sortie ;
motif_sortie ; commentaire. Avertissement spread >4 bp dans le
commentaire de la ligne ENTREE (`ALERTE_SPREAD`), aucun trade bloqué.
Un modèle vide avec en-têtes est fourni : `journal_modele.csv`.

## 8. Critères figés AVANT lancement (repris de votre mission)
Forward démo 8 semaines. **Arrêt si** : coût réel moyen >3 bp sur
15 trades, ou écart d'exécution moyen >0,15 R, ou toute violation
d'un garde-fou. **Achat d'un challenge seulement si** coût réel
≤3 bp ET espérance par tentative positive avec P=21 % (prix, taille,
partage à fournir ; le calcul se fera avec ces paramètres réels,
compte tenu du remboursement éventuel). Interdits inchangés :
modifier la règle, ajouter un filtre, optimiser un paramètre,
brancher sur un compte réel.

## 9. Déploiement pas à pas
1. Compte DÉMO chez le broker (5 000 $, même symbole USTECH que le
   futur forward). 2. Copier `ORB125_EA.mq5` dans
   `MQL5/Experts/ORB125/`, compiler (F7). 3. Graphique USTECH **M1**,
   glisser l'EA, cocher « Autoriser le trading algorithmique »
   (et bouton Algo Trading de la barre d'outils activé). 4. Vérifier
   le journal Experts : ligne `ORB125 SPECS` cohérente, décalage
   vérifié (§4) sur le graphique avant le premier jour. 5. Laisser
   tourner en continu (VPS recommandé : latence faible, pas de coupure
   à 15h59 ; choisir le VPS après la vérification d'heure, car
   l'horloge du VPS ne change rien — seule compte l'heure serveur du
   broker). 6. Chaque semaine : relever le CSV, les lignes
   CONTROLE_HEURE_*, les trades sautés, appliquer les critères §8.
**Avant de brancher un jour sur une prop firm (pas maintenant)** :
vérifier sur les règles OFFICIELLES de la firme — EA autorisés ou
interdits (certaines interdisent le trading algorithmique ou le HFT),
fenêtre d'actualités (trading interdit autour des annonces ?),
copie de trades / comptes multiples, usage de VPS et d'EA tiers,
définition exacte de la perte journalière (equity intrajournalière
vs balance de clôture), swaps et horaires du symbole. Aucun de ces
points ne se devine depuis la publicité.

## 10. Ce que ce code ne fait pas (délibérément)
Pas de filtre de spread, pas de filtre d'actualité, pas de calendrier
de fériés (aligné sur le backtest, §3), pas de rattrapage d'un signal
déjà passé si l'EA démarre en retard (journalisé
`SIGNAL_PASSE_NON_RATTRAPE`), pas de take-profit, pas de second
trade. Toute demande de ce type serait une modification de la règle
figée et exigerait un nouvel amendement au registre.
