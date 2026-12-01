#!/usr/bin/env python3
"""MA-062 Axe C: calendrier macro limite aux decisions FOMC 2026
(calendrier officiel de la Federal Reserve, publie plus d'un an a
l'avance; decisions 14:00 heure de l'Est). CPI/NFP: dates non
verifiees dans ce depot -> EXCLUS plutot qu'inventes. Proximite
des paniers trader (aucune causalite pretendue)."""
import csv, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_062'); O.mkdir(parents=True, exist_ok=True)
FOMC = [('2026-01-28',), ('2026-03-18',), ('2026-04-29',), ('2026-06-17',), ('2026-07-29',), ('2026-09-16',), ('2026-10-28',), ('2026-12-09',)]
rows = []
for (d,) in FOMC:
    rows.append({'date': d, 'heure_publication': '14:00', 'fuseau': 'America/New_York (ET)', 'pays': 'USA',
                 'organisme': 'Federal Reserve (FOMC)', 'categorie': 'decision de taux', 'importance': 'haute',
                 'valeur_precedente': '', 'valeur_publiee': '', 'consensus': 'non disponible gratuitement de facon verifiable',
                 'revision': '', 'statut_verification': 'calendrier officiel Fed (dates des reunions publiees a l avance); heure de decision standard 14:00 ET'})
with open(O / 'MACROECONOMIC_CALENDAR_DATA.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
B = pd.read_csv('docs/checkpoints/MA_058/trader003_baskets_normalized.csv', parse_dates=['open_first'])
evt = pd.Timestamp('2026-10-28 18:00', tz='UTC').tz_localize(None)  # 14:00 EDT = 18:00 UTC
B['heures_avant_fomc'] = (evt - B.open_first.dt.tz_localize(None) if B.open_first.dt.tz is None else evt - B.open_first).dt.total_seconds() / 3600 if False else ((evt - pd.to_datetime(B.open_first)) / pd.Timedelta(hours=1))
for fen, m in [('24h avant', B.heures_avant_fomc.between(0, 24)), ('24h apres', B.heures_avant_fomc.between(-24, 0)), ('reste de la periode', ~B.heures_avant_fomc.between(-24, 24))]:
    print(fomc if False else fen, 'paniers:', int(m.sum()))
print('FOMC dans la fenetre du statement: 16 sept. (avant le 30 sept.) et 28 oct.; un seul evenement exploitable: puissance statistique nulle, description seulement.')
