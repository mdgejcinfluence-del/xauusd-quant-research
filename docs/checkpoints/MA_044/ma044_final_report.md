# MA-044 — Rapport final: le filtre manquant est le retournement, pas l'impulsion
Perimetre respecte: aucun parametre MA-043 modifie; seules les
premieres entrees etudiees; aucune optimisation du P&L.
BASE (trigger MA-043 Mode B rejoue sur les memes journees):
247 signaux, recall 28/41 = 0,683, 220 faux positifs, erreur
temporelle mediane 480 s, ratio paniers simules/reels 6,02.
FILTRES SUR CE TRIGGER (trigger_candidate_results.csv): session,
z-score plus severe, deviation, spread, volatilite reduisent les
faux positifs a peu pres proportionnellement au recall (aucun
pouvoir discriminant propre); le filtre 'ralentissement' tue tout
(recall 0,024): les vraies entrees ne sont pas des entrees en
ralentissement au sens lent, ce sont des entrees en retournement
engage.
TRIGGER CANDIDAT RETOURNEMENT (meme sur-extension, ret3 dans le
sens du trade, cooldown 30 min): 119 signaux, recall 25/41 =
0,610, 99 faux positifs (-55% vs base), erreur mediane 120 s
(4x meilleure). Par flux: T1 4/5, T3 21/36, T4 non testable (n=1).
VERDICT — Resultat A limite, honnetement borne:
iroharo_initial_trigger_v1.yaml est produit comme CANDIDAT
ESTIME/NON CONFIRME. Il ameliore nettement la precision temporelle
et divise les faux positifs par deux pour un recall legerement
inferieur, mais: 41 entrees testables seulement, jours partiels,
cotations proxy decalees (0,97 USD median mesures en MA-043, du
meme ordre que les seuils), et 39% des entrees reelles restent
sans signal a +-15 min. Ce candidat n'est ni confirme ni
qualifiable: la confirmation exige les ticks HFM XAUUSDc de
septembre-novembre 2026 ou une prospective preenregistree avec
ces parametres figes. Le moteur mecanique MA-043 reste reproduit;
le trigger d iroharo reste, a ce niveau de preuve, une
approximation de travail — pas une identification.