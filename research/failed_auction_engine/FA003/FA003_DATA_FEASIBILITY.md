# FA003_DATA_FEASIBILITY — matrice de faisabilité sur les données META ALPHA
Données (audits FA-002/MRE-001, inchangés) : XAUUSD M1 bid/ask
2021–2026 non contigu (239 328 M5), fuseau non confirmé, barres
figées 24–43 %/mois, spreads mesurés 1,5–2,5 bp médians ; pas de
carnet, pas de flux signé, tick volume absent/PARTIEL ; reconstruction
causale éprouvée (troncation 200/200 en FA-002/IC-002/MRE-001).
| Méthode | Données requises | Disponibles | Faisabilité |
|---|---|---|---|
| M1 sweep+réintégration | Prix M5 | Oui | Faisable — DÉJÀ MESURÉE, ne pas refaire |
| M2 Barros/IB intraday | Prix + convention de session | Oui (heure enregistrée) | Faisable — déjà secondaire FA-002 |
| M2b Revisite Barros multi-jours | Prix D1/M5 + jours de session | Oui | **Faisable, jamais mesurée** |
| M3 Acceptation (temps/TPO) | Prix + temps par niveau | Oui | **Faisable, jamais mesurée** |
| M4 Contexte VA/POC-TPO | Profils TPO ex ante | Oui (lourd mais causal) | Faisable, jamais mesurée |
| M6 Order flow/absorption | Carnet, flux signé | **Non** | **INFaisable — abandonnée** |
| M7 Poor high/low | TPO multi-sessions | Oui | Faisable, jamais mesurée |
Coûts : mesurables bid/ask ; commission inconnue ; slippage en
scénarios étiquetés (règles permanentes). Aucun achat de données.
