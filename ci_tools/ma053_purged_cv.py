#!/usr/bin/env python3
"""MA-053 Composant D: Purged Cross-Validation + embargo sur
intervalles de labels [label_start_ts, label_end_ts].
Aucun K-Fold aleatoire: blocs chronologiques uniquement."""
import pandas as pd

def build_chronological_splits(events: pd.DataFrame, n_splits: int):
    ev = events.sort_values('label_start_ts').reset_index(drop=True)
    blocs = []
    taille = len(ev) // n_splits
    for k in range(n_splits):
        debut = k * taille; fin = len(ev) if k == n_splits - 1 else (k + 1) * taille
        test = ev.iloc[debut:fin]
        blocs.append({'split_id': k, 'test': test,
                      'test_start': test.label_start_ts.min(), 'test_end': test.label_end_ts.max()})
    return ev, blocs

def apply_purging(train: pd.DataFrame, test_interval, embargo_seconds: int):
    """Supprime du train tout evenement dont l'intervalle chevauche
    l'intervalle test elargi de l'embargo apres la fin de test."""
    debut_test, fin_test = test_interval
    fin_embargo = fin_test + pd.Timedelta(seconds=embargo_seconds)
    chevauche = (train.label_start_ts <= fin_embargo) & (train.label_end_ts >= debut_test)
    purges = train[chevauche]
    embargoes = train[(train.label_start_ts > fin_test) & (train.label_start_ts <= fin_embargo)]
    kept = train[~chevauche]
    return kept, len(purges), len(embargoes)

def rapport_splits(events: pd.DataFrame, n_splits=5, embargo_seconds=900):
    ev, blocs = build_chronological_splits(events, n_splits)
    lignes = []
    for b in blocs:
        test = b['test']; train = ev.drop(index=test.index)
        kept, n_purges, n_embargoes = apply_purging(train, (b['test_start'], b['test_end']), embargo_seconds)
        lignes.append({'split_id': b['split_id'], 'train_start': kept.label_start_ts.min() if len(kept) else None,
                       'train_end': kept.label_end_ts.max() if len(kept) else None,
                       'test_start': b['test_start'], 'test_end': b['test_end'],
                       'n_train_before_purge': len(train), 'n_train_after_purge': len(kept),
                       'n_test': len(test), 'n_purged': n_purges, 'n_embargoed': n_embargoes})
    return pd.DataFrame(lignes)
