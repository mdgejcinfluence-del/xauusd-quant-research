# OVERNIGHT-124 — RAPPORT FINAL : REJETÉE
Spec `SPEC_OVERNIGHT_124.json` SHA `ee50fded…`, préenregistrée registre
738 (+ correction SHA 739) AVANT calcul. Règle unique, aucun paramètre :
long USTECH de la clôture RTH (16h ET) à l'ouverture RTH suivante, 1×.
Avertissement de la spec : hypothèse inspirée de la décomposition
descriptive des mêmes données — même un succès n'aurait pas validé.

## Résultats (1 485 nuits, 2022-01 → 2026-08)
| Coût/nuit (aller-retour, modélisé) | Moy./nuit | Total | PF | Sharpe | DD max | p (t-test) |
|---|---|---|---|---|---|---|
| 0 bp (brut) | +5,68 bp | +132,5 % | 1,25 | 1,09 | −20,9 % | 0,0042 |
| 1 bp | +4,68 bp | +100,4 % | 1,20 | 0,90 | −22,7 % | 0,0149 |
| 2 bp | +3,68 bp | +72,7 % | 1,16 | 0,71 | −24,5 % | 0,0436 |
| **5 bp (principal figé)** | **+0,68 bp** | **+10,6 %** | **1,03** | **0,13** | **−29,8 %** | **0,376** |
| 10 bp | −4,32 bp | −47,3 % | 0,85 | −0,83 | −56,0 % | 0,978 |

Comparateurs bruts : buy & hold +80,4 %, Sharpe 0,49, DD −35,2 % ;
jambe séance seule −22,6 %, Sharpe −0,27. **Coût d'équilibre : 5,68 bp
par nuit** — tout l'effet tient dans moins de 6 points de base par jour.
Par année à 5 bp : 2022 −24,3 % ; 2023 +7,1 % ; 2024 +12,4 % ;
2025 +6,8 % ; 2026 +13,7 % (4/5 positives, mais 2022 très négative).
Seulement 46,9 % de nuits positives en brut : l'effet vient des
grandes nuits, pas d'une régularité.

## Verdict : REJETÉE (critère figé, sans assouplissement)
7 critères sur 8 passent de justesse à 5 bp, mais le critère de
significativité échoue massivement : p = 0,376 contre 0,000403 exigé
(Bonferroni /124). Même en brut sans aucun coût, p = 0,0042 échoue.
L'asymétrie nuit/jour est réelle descriptivement (Sharpe brut 1,09
contre 0,49 pour le buy & hold, DD moindre), mais elle est
**trop faible par nuit (+5,7 bp) pour être distinguée du hasard
après correction de multiplicité, et un spread CFD réel de quelques
points de base par aller-retour quotidien peut l'effacer entièrement**
(le spread HFM réel, jamais reçu, déciderait à lui seul du sort de
cette idée). Aucune variante autorisée (ni autre heure, ni filtre) :
la campagne est close. Si un jour l'export des spreads réels HFM
montrait un coût aller-retour durablement ≤ 1 bp, ce serait une
donnée NOUVELLE justifiant éventuellement un nouveau préenregistrement
— pas une relance de celui-ci.
