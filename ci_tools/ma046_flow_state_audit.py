#!/usr/bin/env python3
"""MA-046: etat entre paniers par flux T (re-entry / continuation?)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_046')
B = pd.read_csv('docs/checkpoints/MA_043/basket_reconstruction.csv', parse_dates=['open_first', 'close_last'])
B = B.sort_values('open_first')
lignes = []
for flow, g in B.groupby('flow_id'):
    precedentes = []
    for _, r in g.iterrows():
        meme = [p for p in precedentes if p.side == r.side]; opposees = [p for p in precedentes if p.side != r.side]
        lignes.append({'basket_id': r.basket_id, 'flow_id': flow, 'side': r.side, 'open_first': r.open_first,
                       'n_positions': r.n_positions,
                       'minutes_depuis_panier_meme_flux': (r.open_first - max(p.close_last for p in precedentes)).total_seconds() / 60 if precedentes else None,
                       'minutes_depuis_meme_sens': (r.open_first - max(p.close_last for p in meme)).total_seconds() / 60 if meme else None,
                       'minutes_depuis_sens_oppose': (r.open_first - max(p.close_last for p in opposees)).total_seconds() / 60 if opposees else None,
                       'numero_sequence_meme_sens': len(meme) + 1})
        precedentes.append(r)
A = pd.DataFrame(lignes); A.to_csv(O / 'flow_T_state_audit.csv', index=False)
print(A.groupby('flow_id').minutes_depuis_panier_meme_flux.median().round(1))
print('part de paniers ouverts < 15 min apres le precedent du meme flux:', round((A.minutes_depuis_panier_meme_flux < 15).mean() * 100, 1), '%')
print(A.groupby('flow_id').apply(lambda g: round((g.minutes_depuis_panier_meme_flux < 15).mean() * 100, 1), include_groups=False))
