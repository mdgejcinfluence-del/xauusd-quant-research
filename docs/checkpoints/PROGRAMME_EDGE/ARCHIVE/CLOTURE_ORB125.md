# CLÔTURE DE LA PISTE ORB-125 — verdict final (règle jamais modifiée)
Date : 2026-12-05. Aucun paramètre ajusté, aucun filtre ajouté,
aucune autre fenêtre relancée. Démo uniquement, aucun achat.

## 1. Séparation des périodes (rejeu « robot en continu »)
Nature exacte de l'exécution : **rejeu Python de la logique de
l'EA sur prix Dukascopy** (bougies M1 mid, collecte CI), **pas une
exécution MT5 réelle**. Coût appliqué dans le rejeu : **0 bp**
(prix exécuté simulé = ouverture de la barre suivante ; le spread
du broker n'a jamais été mesuré, l'EA n'ayant pas tourné chez un
broker). Les espérances « nettes » ci-dessous retranchent le coût
par trade au prorata de la largeur du range de chaque trade.

| Période | Statut | Trades | R total (brut) | R/trade | IC95 du R/trade |
|---|---|---|---|---|---|
| (a) juin-août 2026 | **Déjà dans le backtest** (données lues, non hors échantillon) | 58 | −11,25 R | −0,194 | [−0,452 ; +0,064] |
| (b) sept.-déc. 2026 | **Seule période vraiment hors échantillon** | 52 | −1,32 R | −0,026 (brut) ; −0,067 à 2 bp ; −0,087 à 3 bp ; −0,108 à 4 bp | **[−0,343 ; +0,292]** |

Ce que (b) permet de conclure : l'espérance hors échantillon est
**compatible avec zéro et avec des valeurs négatives comme
modérément positives** ; aucun signe d'avantage. Ce que (b) ne
permet PAS : ni prouver un edge (borne haute +0,29 R trop large,
52 trades donnent un effet détectable d'environ ±0,31 R), ni
prouver l'absence totale d'effet. En revanche, (b) suffit pour le
critère de décision ci-dessous, car même son espérance ponctuelle
est négative dès 2 bp de coût.

## 2. P(passage) Hyper Growth recalculée (bootstrap, P calculée)
Méthode : tirages avec remise dans la distribution des R observés
(20 000 chemins), risque 0,5 %/trade du capital courant, cible
+10 %, DD statique −6 %, temps illimité (plafond 5 000 trades),
payout modélisé = 80 % du profit positif d'un compte financé vivant
à 6 mois. Prix de tentative 540 $ et compte 100 k$ **illustratifs**
(vous ne m'avez jamais fourni prix/taille/partage réels : l'EV en
euros reste conditionnelle à ces paramètres, son SIGNE ici ne
dépend pas d'eux car le terme de gain est trop petit).

| Avantage utilisé | Coût | P(passage) calculée | Survie financé 6 mois | EV/tentative (illustrative) | Coût par passage |
|---|---|---|---|---|---|
| (b) hors échantillon | 2 bp | **9,3 %** | 44,3 % | **−470 $** | 5 794 $ |
| (b) hors échantillon | 3 bp | **5,8 %** | 36,3 % | **−510 $** | 9 334 $ |
| (b) hors échantillon | 4 bp | 3,6 % | 29,7 % | −527 $ | 14 835 $ |
| Backtest complet (pour mémoire) | 2 bp | 70,6 % | 81,5 % | +2 732 $ | 765 $ |
| Backtest complet (pour mémoire) | 3 bp | 61,8 % | 76,6 % | +1 856 $ | 874 $ |
| Backtest complet (pour mémoire) | 4 bp | 52,0 % | 70,6 % | +1 105 $ | 1 039 $ |

L'écart entre les deux lignes est tout le problème : les chiffres
séduisants (70 %, EV positive) viennent de l'avantage MESURÉ SUR
LES DONNÉES DU BACKTEST (déjà lues, biaisées en sa faveur) ; dès
qu'on utilise l'avantage hors échantillon, P(passage) tombe à
6-9 % et l'EV devient nettement négative.

## 3. Application du critère fixé d'avance
Critère : achat seulement si coût réel ≤3 bp ET espérance par
tentative positive avec P calculée.
- Coût réel ≤3 bp : **non établi** (jamais mesuré chez un broker ;
  le forward MT5 qui devait le mesurer n'a pas été exécuté).
- Espérance positive à P calculée (avantage hors échantillon) :
  **non** (−470 $ à 2 bp, −510 $ à 3 bp).
Le critère n'est pas rempli, sur aucun de ses deux volets.

## Verdict final sur le choix 2 (5 lignes)
1. Non : n'achetez pas de challenge pour ORB-125.
2. Hors échantillon (52 trades) : −0,026 R/trade brut, −0,067 à 2 bp, IC95 [−0,34 ; +0,29] — aucun avantage démontré.
3. P(passage) Hyper Growth recalculée avec cet avantage : 9,3 % à 2 bp, 5,8 % à 3 bp (contre 21 % supposés et 70 % en avantage de backtest).
4. Espérance par tentative : −470 à −510 $ (prix illustratif 540 $) ; coût réel jamais mesuré, donc le critère fixé d'avance échoue deux fois.
5. La piste ORB-125 est CLOSE et archivée : aucun retest, aucune variante, aucun paramètre touché.

## Archivage
Dossier `FORWARD_ORB125` (spec, protocole, EA v2 compilé 0 erreur,
références robot, journaux) déplacé tel quel sous
`ARCHIVE/FORWARD_ORB125/`. Historique Git et registre intacts ;
résultats négatifs conservés. Réouverture interdite sans nouvelle
hypothèse préenregistrée sur données vierges — ce qui, pour cette
règle précise, n'existe pas.
