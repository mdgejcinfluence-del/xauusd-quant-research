#!/usr/bin/env python3
"""Pipeline v2, job ANALYSE: lit les resultats des campagnes disponibles,
enregistre les connaissances (statuts de familles) et selectionne la
prochaine experience selon des regles explicites et versionnees.
Ecrit reports/meta_alpha/ere_state/NEXT.json (commite par le workflow)."""
import json, pathlib
import pandas as pd

R = pathlib.Path('.')
OUT = R / 'reports/meta_alpha/ere_state/NEXT.json'

def med(df, seg, col):
    g = df[(df.statut == 'OK') & (df.segment == seg)]
    return float(g[col].median()) if len(g) else None

def main():
    knowledge, candidates = {}, []
    p10 = R / 'docs/checkpoints/GO_LIVE_010/GO_LIVE_010_INTERACTION.csv'
    if p10.exists():
        df = pd.read_csv(p10)
        i_d, i_v = med(df, 'decouverte', 'interaction'), med(df, 'validation', 'interaction')
        retenue = i_d is not None and i_v is not None and i_d * i_v > 0 and min(abs(i_d), abs(i_v)) > 0.5
        knowledge['interaction_activite_x_spread'] = {
            'interaction_decouverte_bp': i_d, 'interaction_validation_bp': i_v,
            'verdict': 'RETENUE_A_APPROFONDIR' if retenue else 'REFUTEE_COMME_MODULATION'}
        if not retenue:
            candidates.append({'experience': 'sequences_d_evenements: double rafale vs rafale simple -> decroissance de volatilite +1/+2/+3 barres',
                               'raison': 'les effets simples sont additifs; tester les dependances de sequence'})
    candidates.append({'experience': 'recovery partitions 2020-2026 (registre, backoff)', 'raison': 'confirmation toujours manquante'})
    nxt = {'connaissances': knowledge, 'prochaine_experience': candidates[0] if candidates else None,
           'candidats_en_attente': candidates[1:]}
    OUT.write_text(json.dumps(nxt, indent=1, ensure_ascii=False))
    print(json.dumps(nxt, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
