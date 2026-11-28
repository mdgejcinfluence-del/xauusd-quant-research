#!/usr/bin/env python3
"""MISSION 006 (CI): recuperation autonome des 66 partitions absentes de Kaggle.
Pour chacune: tentative Drive (mecanismes existants), integrite = taille exacte
du manifeste + magie PAR1 + nombre de lignes relu == manifeste. Tout interstitiel
HTML est rejete. Succes -> SHA-256 calcule, partition versee a un dataset Kaggle
post2020 (par lots), registre de disponibilite mis a jour et commite par le
workflow. Echecs journalises avec horodatage (backoff gere par cycles successifs,
jamais de relance humaine, jamais de fichier non conforme substitue)."""
import hashlib, json, pathlib, subprocess, datetime as dt
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[1]
OUT = R / 'docs/checkpoints/RECOVERY_006'; OUT.mkdir(parents=True, exist_ok=True)
REG = OUT / 'AVAILABILITY.json'

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 22), b''): h.update(ch)
    return h.hexdigest()

def main():
    inv = {p['name']: p for p in json.loads((R / 'reports/meta_alpha/INVENTORY_348_EXHAUSTIVE.json').read_text())['partitions']}
    audit = pd.read_csv(R / 'docs/checkpoints/KAGGLE_AUDIT_005/KAGGLE_PHYSICAL_INVENTORY.csv')
    absent = [r for r in audit.to_dict('records') if r['statut'] == 'ABSENTE']
    reg = json.loads(REG.read_text()) if REG.exists() else {'recovered': {}, 'attempts': []}
    todo = [r for r in absent if r['partition'] not in reg['recovered']]
    n_att = {}
    for a in reg['attempts']: n_att[a['partition']] = n_att.get(a['partition'], 0) + 1
    todo.sort(key=lambda r: n_att.get(r['partition'], 0))  # rotation: les moins tentees d'abord (backoff par partition)
    print(f"absentes: {len(absent)}, deja recuperees: {len(absent)-len(todo)}, a tenter: {len(todo)}", flush=True)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    new_ok = []
    for r in todo[:20]:  # lot borne par cycle (backoff entre cycles, pas de martelage)
        p = inv[r['partition']]; local = pathlib.Path(f"/tmp/{p['name']}")
        ok = False
        for fn in ('gdown', 'direct'):
            try:
                if fn == 'gdown':
                    subprocess.run(['gdown', '-q', '--output', str(local), p['drive_id']], capture_output=True, timeout=900)
                else:
                    import requests as rq
                    url = f"https://drive.usercontent.google.com/download?id={p['drive_id']}&export=download&confirm=t"
                    with rq.get(url, stream=True, timeout=900, headers={'User-Agent': 'Mozilla/5.0'}) as resp:
                        resp.raise_for_status()
                        with open(local, 'wb') as f:
                            for ch in resp.iter_content(1 << 20): f.write(ch)
            except Exception as e:
                print('dl exception', p['name'], fn, type(e).__name__, flush=True)
            if local.exists() and local.stat().st_size == p['file_bytes']:
                with open(local, 'rb') as f: magic = f.read(4)
                if magic == b'PAR1':
                    try:
                        n = len(pd.read_parquet(local, columns=[pd.io.parquet.read_schema(local).names[0]]))
                    except Exception:
                        n = -1
                    if n == p['rows']:
                        ok = True; break
                    print('integrite lignes KO', p['name'], n, 'attendu', p['rows'], flush=True)
            if local.exists(): local.unlink()
        reg['attempts'].append({'partition': p['name'], 'when': stamp, 'result': 'OK' if ok else 'ECHEC_DRIVE'})
        if ok:
            reg['recovered'][p['name']] = {'sha256': sha(local), 'bytes': p['file_bytes'], 'rows': p['rows'], 'when': stamp, 'source': 'Drive->Kaggle'}
            new_ok.append(local.name)
            local.rename(pathlib.Path(f"/tmp/recovered_{p['name']}"))
            print('RECOVERED', p['name'], flush=True)
        REG.write_text(json.dumps(reg, indent=1))
    # upload Kaggle des partitions nouvellement recuperees (un dataset versionne par lot)
    if new_ok:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi(); api.authenticate(); user = api.config_values.get('username')
        folder = pathlib.Path('/tmp/kaggle_recovery'); folder.mkdir(exist_ok=True)
        for name in new_ok: subprocess.run(['cp', f'/tmp/recovered_{name}', str(folder / name)])
        ds = f'xauusd-post2020-b{len([k for k in reg if k.startswith("dataset_")])+1:02d}'
        (folder / 'dataset-metadata.json').write_text(json.dumps({'title': ds, 'id': f'{user}/{ds}', 'licenses': [{'name': 'other'}]}))
        try:
            api.dataset_create_new(str(folder), public=False, quiet=True); print('Kaggle dataset cree:', ds, flush=True)
        except Exception as e:
            print('Kaggle create:', type(e).__name__, str(e)[:200], flush=True)
            ds = 'UPLOAD_ECHEC_A_REPRENDRE'
        reg[f'dataset_{ds}'] = {'files': new_ok, 'when': stamp}
        REG.write_text(json.dumps(reg, indent=1))
    print('registre:', len(reg['recovered']), 'recuperees au total', flush=True)

if __name__ == '__main__':
    main()
