#!/usr/bin/env python3
"""MA-039 (preenregistre seq614): rejeu janvier-septembre 2026 avec prix
et volumes ponderes pour la baseline financiere et les experiences a un
facteur. Moteur derive de ma033 (gele), etendu: entree (prix, facteur de
lot), prix moyen pondere, sortie temporelle et rythmes journaliers en
options explicites. Controle obligatoire: REF-C mars-septembre doit
reproduire les 4 045 paniers et +14 057,5bp de MA-028/MA-038."""
import hashlib, json, pathlib, zipfile
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_039'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def simuler(bid, ask, temps, cap=5, stop=-60.0, cible=3.7, pas=7.8, seuil=15.0,
            facteurs=None, duree_max_min=None, max_par_jour=None, susp_apres_stops=None,
            fermer_au_renforcement=None):
    n = len(bid); mid = (bid + ask) / 2.0
    ret30 = np.full(n, np.nan); ret3 = np.full(n, np.nan)
    ret30[30:] = (mid[30:] / mid[:-30] - 1) * 10000
    ret3[3:] = (mid[3:] / mid[:-3] - 1) * 10000
    ete = np.array([pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') for t in temps])
    paniers, etat, debut, dd = [], None, None, 0.0
    par_jour, stops_jour = {}, {}
    def fermer(tfin, s, e, pnl, ouvert, stoppe, motif):
        prix = [p for p, _ in e]; fac = [f for _, f in e]
        pm = float(np.average(prix, weights=fac))
        paniers.append({'debut': str(debut), 'fin': str(tfin), 'signe': s, 'n_positions': len(e),
                        'facteur_volume_total': float(sum(fac)), 'prix_moyen': pm,
                        'prix_premier': prix[0], 'prix_dernier': prix[-1],
                        'pnl_bp': float(pnl), 'dd_bp': float(dd), 'ouvert': ouvert,
                        'stop': bool(stoppe), 'motif': motif})
    for i in range(n):
        t = temps[i]
        if etat is not None and (t - temps[i-1]).total_seconds() > 600:
            s, e = etat; pm = float(np.average([p for p, _ in e], weights=[f for _, f in e]))
            fermer(temps[i-1], s, e, s * (mid[i-1] / pm - 1) * 10000, 1, False, 'censure_trou')
            etat = None; continue
        if etat is not None:
            s, e = etat; pm = float(np.average([p for p, _ in e], weights=[f for _, f in e]))
            fl = s * (mid[i] / pm - 1) * 10000; dd = min(dd, fl)
            gain = s * ((bid[i] if s > 0 else ask[i]) / pm - 1) * 10000
            if gain >= cible:
                fermer(t, s, e, gain, 0, False, 'cible'); etat = None; continue
            if stop is not None and fl <= stop:
                fermer(t, s, e, gain, 0, True, 'stop')
                j = str(debut)[:10]; stops_jour[j] = stops_jour.get(j, 0) + 1
                etat = None; continue
            if duree_max_min is not None and (t - debut).total_seconds() >= duree_max_min * 60:
                fermer(t, s, e, gain, 0, False, 'sortie_temporelle'); etat = None; continue
            if fermer_au_renforcement is not None and len(e) >= fermer_au_renforcement and -s * (mid[i] / e[-1][0] - 1) * 10000 >= pas:
                fermer(t, s, e, gain, 0, False, 'fermeture_au_renforcement'); etat = None; continue
            if len(e) < cap and -s * (mid[i] / e[-1][0] - 1) * 10000 >= pas:
                f = facteurs[len(e)] if facteurs else 1.0
                e.append((float(ask[i] if s > 0 else bid[i]), float(f)))
            continue
        if i < 31: continue
        if not (4 <= t.hour + (3 if ete[i] else 2) < 19): continue
        jour = str(t)[:10]
        if max_par_jour is not None and par_jour.get(jour, 0) >= max_par_jour: continue
        if susp_apres_stops is not None and stops_jour.get(jour, 0) >= susp_apres_stops: continue
        if np.isnan(ret30[i]) or np.isnan(ret3[i]): continue
        s = 0
        if ret30[i] <= -seuil and ret3[i] >= 0: s = 1
        elif ret30[i] >= seuil and ret3[i] <= 0: s = -1
        if s:
            etat, debut, dd = (s, [(float(ask[i] if s > 0 else bid[i]), 1.0)]), t, 0.0
            par_jour[jour] = par_jour.get(jour, 0) + 1
    if etat is not None:
        s, e = etat; pm = float(np.average([p for p, _ in e], weights=[f for _, f in e]))
        fermer(temps[-1], s, e, s * (mid[-1] / pm - 1) * 10000, 1, False, 'censure_fin')
    return paniers

VARIANTES = [
    ('REF-C', {}), ('V01_STOP40', {'stop': -40.0}), ('V04_CAP8', {'cap': 8}),
    ('V12_CAP8_STOP40', {'cap': 8, 'stop': -40.0}),
    ('A_CAP2', {'cap': 2}), ('A_CAP3', {'cap': 3}),
    ('A_DECR', {'facteurs': [1.0, 0.8, 0.6, 0.4, 0.2]}),
    ('B_STOP30', {'stop': -30.0}), ('B_STOP80', {'stop': -80.0}),
    ('B_TEMPO120', {'duree_max_min': 120}),
    ('D_MAX10J', {'max_par_jour': 10}), ('D_SUSP2STOPS', {'susp_apres_stops': 2}),
    ('A_CAP4', {'cap': 4}), ('B_FERM5', {'fermer_au_renforcement': 4}),
    ('B_TEMPO30', {'duree_max_min': 30}), ('B_TEMPO60', {'duree_max_min': 60}),
    ('AB_CAP4_TEMPO60', {'cap': 4, 'duree_max_min': 60}),
]

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma039'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'], nom, path=str(tmp), force=True, quiet=True)
        cible = None
        for c in list(tmp.glob(nom + '*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible = p
        assert sha256(cible) == man[nom]['sha256_source'], nom
        frames.append(pd.read_parquet(cible)[['timestamp_utc', 'bid', 'ask']]); cible.unlink()
        print(nom, 'SHA OK', flush=True)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df = df[(df.timestamp_utc >= '2026-01-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    bid, ask, temps = bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index
    controles = {}
    for nom, cfg in VARIANTES:
        p = simuler(bid, ask, temps, **cfg)
        pd.DataFrame(p).to_csv(OUT / f'PANIERS_{nom}.csv', index=False)
        ms = [x for x in p if '2026-03-01' <= x['debut'] < '2026-10-01']
        controles[nom] = {'paniers_jan_sept': len(p), 'paniers_mars_sept': len(ms),
                          'pnl_bp_mars_sept': round(sum(x['pnl_bp'] for x in ms), 1)}
        print(nom, controles[nom], flush=True)
    ref = controles['REF-C']
    controles['controle_refc_ok'] = ref['paniers_mars_sept'] == 4045 and abs(ref['pnl_bp_mars_sept'] - 14057.5) < 1.0
    (OUT / 'BASKETS_CONTROL_MA039.json').write_text(json.dumps(controles, indent=1))
    print('CONTROLE REF-C:', controles['controle_refc_ok'], flush=True)

if __name__ == '__main__':
    import traceback
    try:
        main()
    except Exception:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / 'CI_ERROR_LOG.txt').write_text(traceback.format_exc())
        raise
