"""Module 1 - Donnees: chargement, trous, fuseau, jours de bourse,
decoupe figee 60/20/20 (recherche/validation/verrou scelle) AVANT toute
recherche, et registre des donnees deja lues (data_registry.json)."""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd

REGISTRY_PATH = Path(__file__).with_name('data_registry.json')

def _load_registry():
    if REGISTRY_PATH.exists(): return json.loads(REGISTRY_PATH.read_text())
    return {'lectures': [], 'segments_scelles': {}}

def _save_registry(r): REGISTRY_PATH.write_text(json.dumps(r, indent=1))

def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 20), b''): h.update(bloc)
    return h.hexdigest()

def controler_trous(df, freq_attendue='D'):
    """Retourne un rapport de trous: jours manquants en semaine (lun-ven)
    pour du D1, ou ecart anormal entre barres pour de l'intraday."""
    ts = pd.to_datetime(df['ts'])
    if freq_attendue == 'D':
        jours = pd.Series(ts.dt.date.unique())
        attendus = pd.bdate_range(jours.min(), jours.max()).date
        manquants = sorted(set(attendus) - set(jours))
        return {'jours_presents': int(len(jours)), 'jours_ouvres_attendus': int(len(attendus)),
                'jours_manquants_hors_feries_possibles': [str(m) for m in manquants],
                'avertissement': 'feries non distingues: tout trou doit etre explique avant usage'}
    ecarts = ts.diff().dropna()
    med = ecarts.median()
    gros = ecarts[ecarts > 5 * med]
    return {'barres': int(len(df)), 'ecart_median_s': float(med.total_seconds()),
            'gros_trous': int(len(gros)), 'plus_gros_trou_s': float(ecarts.max().total_seconds())}

def vers_seance(df, fuseau='America/New_York'):
    out = df.copy()
    ts = pd.to_datetime(out['ts'])
    if ts.dt.tz is None: ts = ts.dt.tz_localize('UTC')
    out['ts_locale'] = ts.dt.tz_convert(fuseau)
    out['date_seance'] = out['ts_locale'].dt.date.astype(str)
    out['minute_seance'] = out['ts_locale'].dt.hour * 60 + out['ts_locale'].dt.minute
    return out

def decoupe_figee(df, colonne_temps='ts'):
    """60% recherche / 20% validation / 20% verrou, par temps, figee.
    Le verrou n'est JAMAIS retourne par cette fonction: seulement ses bornes."""
    idx = np.arange(len(df))
    n = len(df); a, b = int(0.6 * n), int(0.8 * n)
    return {'recherche': df.iloc[idx[:a]].copy(), 'validation': df.iloc[idx[a:b]].copy(),
            'verrou_bornes': (str(df[colonne_temps].iloc[b]), str(df[colonne_temps].iloc[-1])),
            'n_total': n, 'n_recherche': a, 'n_validation': b - a, 'n_verrou': n - b}

def enregistrer_lecture(instrument, periode, segment, lu_par, sha=''):
    r = _load_registry()
    r['lectures'].append({'instrument': instrument, 'periode': periode, 'segment': segment,
                          'lu_par': lu_par, 'sha256_donnees': sha})
    _save_registry(r)

def deja_lu(instrument, segment):
    r = _load_registry()
    return [l for l in r['lectures'] if l['instrument'] == instrument and l['segment'] == segment]
