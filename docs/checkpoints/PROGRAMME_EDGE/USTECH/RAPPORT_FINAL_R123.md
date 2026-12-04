# USTECH R1/R2/R3 — RAPPORT FINAL (spec figée 0e051f43, registre 710)

Données : 56/56 mois (2022-01 → 2026-08), 0 trou après réparations
ciblées, aucune interpolation. Découpe : dev < 2024-05-02,
validation < 2025-07-02, test lu **une seule fois** après dev+val.
Coûts §10 : 3/6/9 bp (1×/2×/3×). Bonferroni : 109 tests déclarés.
Note R2 2022 : EMA200 D1 exige ~200 jours d'historique depuis
2022-01 → seulement 8 trades en 2022 (limite déclarée, pas cachée).

## Par règle et par année (frais 2×)

### R1 — cassure d'ouverture (694 trades)
| Année | n | Win % | PF | Esp. R | Pire | DD 0,5 % | DD 1 % |
|---|---|---|---|---|---|---|---|
| 2022 (baissière) | 131 | 48,9 | 0,967 | −0,014 | −1,26 | −6,1 | −11,9 |
| 2023 | 149 | 52,3 | 0,914 | −0,040 | −1,69 | −5,8 | −11,4 |
| 2024 | 162 | 45,7 | 0,843 | −0,078 | −1,47 | −9,9 | −19,1 |
| 2025 | 157 | 52,9 | 0,942 | −0,023 | −1,25 | −6,3 | −12,3 |
| 2026 | 95 | 46,3 | 0,739 | −0,115 | −1,20 | −9,2 | −17,7 |
Dev −0,042 R · Val −0,026 R · **Test −0,094 R (PF 0,775)** ·
à 1× test −0,031 R, à 3× −0,156 R. Hasard val : 89,1ᵉ percentile (< p90).

### R2 — creux RSI(2)/VWAP (470 trades)
| Année | n | Win % | PF | Esp. R | Pire | DD 0,5 % | DD 1 % |
|---|---|---|---|---|---|---|---|
| 2022 (baissière) | 8 | 50,0 | 0,137 | −0,562 | −1,33 | −1,9 | −3,8 |
| 2023 | 106 | 35,8 | 0,136 | −0,516 | −1,40 | −24,0 | −42,4 |
| 2024 | 151 | 49,0 | 0,267 | −0,343 | −2,50 | −23,2 | −41,2 |
| 2025 | 122 | 39,3 | 0,204 | −0,464 | −1,61 | −24,9 | −43,7 |
| 2026 | 83 | 53,0 | 0,469 | −0,192 | −1,34 | −8,0 | −15,4 |
Dev −0,486 R · Val −0,359 R · **Test −0,320 R (PF 0,311)**.
Hasard val : 30,2ᵉ percentile. Cause structurelle : cible VWAP
proche de l'entrée contre stop 1,5 ATR → gains plafonnés ~0,2R,
pertes pleines −1R.

### R3 — momentum de fin de séance (295 trades)
| Année | n | Win % | PF | Esp. R | Pire | DD 0,5 % | DD 1 % |
|---|---|---|---|---|---|---|---|
| 2022 (baissière) | 78 | 46,2 | 0,796 | −0,096 | −1,35 | −8,2 | −15,8 |
| 2023 | 55 | 34,5 | 0,281 | −0,424 | −1,50 | −11,5 | −21,8 |
| 2024 | 54 | 22,2 | 0,180 | −0,643 | −1,60 | −16,1 | −29,7 |
| 2025 | 65 | 40,0 | 0,443 | −0,317 | −1,60 | −9,2 | −17,7 |
| 2026 | 43 | 39,5 | 0,432 | −0,336 | −1,63 | −7,2 | −13,9 |
Dev −0,272 R · Val −0,511 R · **Test −0,304 R (PF 0,440)**.
Hasard val : 0,6ᵉ percentile (pire que le hasard).

## Challenge (val+test, fenêtres 60 j, +15 % / DD 8 % / jour 4 %)
| Règle | Risque | Réussite | Échec DD | Échec jour | Délai |
|---|---|---|---|---|---|
| R1 | 0,5 % | 0,0 % | 0,0 % | 0,0 % | 100 % |
| R1 | 1 % | 0,0 % | 14,7 % | 0,0 % | 85,3 % |
| R2 | 0,5 % | 0,0 % | 3,9 % | 0,0 % | 96,1 % |
| R2 | 1 % | 0,0 % | 30,5 % | 17,7 % | 51,8 % |
| R3 | 0,5 % | 0,0 % | 0,0 % | 0,0 % | 100 % |
| R3 | 1 % | 0,0 % | 12,5 % | 0,0 % | 87,5 % |

Référence : buy & hold USTECH même période **+80,4 %**.
Bonferroni (val+test) : aucune espérance positive — R2 (t=−8,0) et
R3 (t=−5,6) sont significativement *négatives*, R1 non significative.

## Verdict (critère figé, aucun assouplissement)
**R1, R2, R3 : REJETÉES.** Espérance négative en développement,
validation ET test final, pour chaque année y compris 2022,
en dessous du p90 du hasard, 0 % de réussite au challenge.
Aucune ne dépend « seulement des années haussières » : elles
perdent aussi dans les années haussières. Aucun réglage tenté.
Démo uniquement ; aucun modèle validé.
