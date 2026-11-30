#!/usr/bin/env python3
"""MA-042 (seq623): moteur de gestion d'inventaire DCA sans martingale.
Entree REF-C inchangee; seuls les mecanismes d'inventaire varient.
Prix moyen PONDERE par les volumes reels; P&L position par position en
USD (contrat 1, lot unitaire 0,01 par unite de facteur). Anti-martingale:
facteurs constants ou decroissants, plafond fixe avant ouverture."""
import hashlib, json, pathlib, zipfile
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_042'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]
LOT_U = 0.01

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def prix_moyen(pos):  # pos: liste (prix, facteur)
    return float(np.average([p for p, _ in pos], weights=[f for _, f in pos]))

def simuler_inv(bid, ask, temps, cap=5, pas=7.8, cible=3.7, stop_bp=-60.0, stop_usd=None,
                pas_vol=False, cond_stabilisation=False, partiel=False, sur_signal=False,
                duree_max_min=None, cible_vol=False):
    n = len(bid); mid = (bid + ask) / 2.0
    ret30 = pd.Series(mid).pct_change(30).to_numpy() * 10000
    ret3 = pd.Series(mid).pct_change(3).to_numpy() * 10000
    vol60 = pd.Series(np.log(mid)).diff().rolling(60).std().to_numpy() * 10000
    ete = np.array([pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') for t in temps])
    paniers, inv, debut, dd_usd, realise_partiel, cible_dyn = [], None, None, 0.0, 0.0, cible
    def exec_px(s): return bid_i if s > 0 else ask_i
    for i in range(n):
        t = temps[i]; bid_i, ask_i = bid[i], ask[i]
        if inv is not None and i > 0 and (t - temps[i-1]).total_seconds() > 600:
            s, pos = inv; pm = prix_moyen(pos)
            px = float(mid[i-1]); argent = sum(s * (px - p) * LOT_U * f for p, f in pos)
            paniers.append({'debut': str(debut), 'fin': str(temps[i-1]), 'signe': s, 'n_positions_max': len(pos),
                            'volume_total': float(sum(f for _, f in pos)), 'prix_moyen': pm,
                            'pnl_usd': argent + realise_partiel, 'dd_usd': dd_usd, 'ouvert': 1, 'motif': 'censure_trou',
                            'duree_min': (temps[i-1] - debut).total_seconds() / 60})
            inv = None; continue
        if inv is not None:
            s, pos = inv; pm = prix_moyen(pos)
            latent = sum(s * (mid[i] - p) * LOT_U * f for p, f in pos); dd_usd = min(dd_usd, latent)
            gain_bp = s * ((bid_i if s > 0 else ask_i) / pm - 1) * 10000
            fl_bp = s * (mid[i] / pm - 1) * 10000
            px = float(bid_i if s > 0 else ask_i)
            def clore(motif, ouvert=0):
                argent = sum(s * (px - p) * LOT_U * f for p, f in pos)
                paniers.append({'debut': str(debut), 'fin': str(t), 'signe': s, 'n_positions_max': len(pos),
                                'volume_total': float(sum(f for _, f in pos)), 'prix_moyen': pm,
                                'pnl_usd': argent + realise_partiel, 'dd_usd': dd_usd, 'ouvert': ouvert,
                                'motif': motif, 'duree_min': (t - debut).total_seconds() / 60})
            if gain_bp >= cible_dyn:
                if partiel and len(pos) > 1:
                    k = (len(pos) + 1) // 2
                    realise_partiel += sum(s * (px - p) * LOT_U * f for p, f in pos[:k])
                    inv = (s, pos[k:]); continue
                clore('cible'); inv = None; continue
            if (stop_bp is not None and fl_bp <= stop_bp) or (stop_usd is not None and latent <= stop_usd):
                clore('stop'); inv = None; continue
            if duree_max_min is not None and (t - debut).total_seconds() >= duree_max_min * 60:
                clore('sortie_temporelle'); inv = None; continue
            # renforcements (jamais de facteur croissant: toujours 1,0)
            declencheur = -s * (mid[i] / pos[-1][0] - 1) * 10000 >= (max(pas, 1.5 * vol60[i]) if pas_vol else pas)
            if len(pos) < cap and declencheur:
                if cond_stabilisation and not (s * ret3[i] >= 0): pass
                elif sur_signal and not ((ret30[i] <= -15 and ret3[i] >= 0) if s > 0 else (ret30[i] >= 15 and ret3[i] <= 0)): pass
                else: pos.append((float(ask_i if s > 0 else bid_i), 1.0))
            continue
        if i < 61: continue
        if not (4 <= t.hour + (3 if ete[i] else 2) < 19): continue
        if np.isnan(ret30[i]) or np.isnan(ret3[i]): continue
        s = 0
        if ret30[i] <= -15 and ret3[i] >= 0: s = 1
        elif ret30[i] >= 15 and ret3[i] <= 0: s = -1
        if s:
            inv, debut, dd_usd, realise_partiel = (s, [(float(ask_i if s > 0 else bid_i), 1.0)]), t, 0.0, 0.0
            cible_dyn = max(cible, 0.8 * vol60[i]) if cible_vol else cible
    if inv is not None:
        s, pos = inv; pm = prix_moyen(pos)
        argent = sum(s * (mid[-1] - p) * LOT_U * f for p, f in pos)
        paniers.append({'debut': str(debut), 'fin': str(temps[-1]), 'signe': s, 'n_positions_max': len(pos),
                        'volume_total': float(sum(f for _, f in pos)), 'prix_moyen': pm,
                        'pnl_usd': argent + realise_partiel, 'dd_usd': dd_usd, 'ouvert': 1, 'motif': 'censure_fin',
                        'duree_min': (temps[-1] - debut).total_seconds() / 60})
    return paniers

VARIANTES = [
    ('INV-0_SINGLE', dict(cap=1)), ('INV-A_DCA_FIXE', dict()),
    ('INV-B_STOP_USD', dict(stop_bp=None, stop_usd=-0.60)),
    ('INV-C_PAS_VOL', dict(pas_vol=True)), ('INV-D_COND_STAB', dict(cond_stabilisation=True)),
    ('INV-E_PARTIEL', dict(partiel=True)), ('INV-F_SUR_SIGNAL', dict(sur_signal=True)),
    ('INV-X1_TEMPO240', dict(duree_max_min=240)), ('INV-X2_CIBLE_VOL', dict(cible_vol=True)),
]

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma042'); tmp.mkdir(exist_ok=True)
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
    # Analyse de retour a la moyenne (phase 1): apres ret30 <= -15bp (setup achat) et >= +15 (vente)
    mid = (bid + ask) / 2.0
    ret30 = pd.Series(mid).pct_change(30).to_numpy() * 10000
    lignes = []
    for horizon in (15, 30, 60, 240):
        fwd = pd.Series(mid).pct_change(horizon).shift(-horizon).to_numpy() * 10000
        for nom, masque, s in [('apres_baisse_-15bp', ret30 <= -15, 1), ('apres_hausse_+15bp', ret30 >= 15, -1)]:
            x = s * fwd[masque & ~np.isnan(fwd)]
            lignes.append({'evenement': nom, 'horizon_min': horizon, 'n': int(len(x)),
                           'retour_moyen_bp': round(float(np.mean(x)), 2), 'mediane_bp': round(float(np.median(x)), 2),
                           'pct_retour_positif': round(float((x > 0).mean() * 100), 1),
                           'pct_retour_au_moins_3.7bp': round(float((x >= 3.7).mean() * 100), 1),
                           'pct_continuation_-60bp': round(float((x <= -60).mean() * 100), 2)})
    (OUT/'02_MARKET_REGIMES').mkdir(parents=True, exist_ok=True)
    pd.DataFrame(lignes).to_csv(OUT/'02_MARKET_REGIMES/mean_reversion_events.csv', index=False)
    controles = {}
    for nom, cfg in VARIANTES:
        p = simuler_inv(bid, ask, temps, **cfg)
        (OUT/'09_EXPERIMENTS').mkdir(parents=True, exist_ok=True)
        pd.DataFrame(p).to_csv(OUT/f'09_EXPERIMENTS/PANIERS_{nom}.csv', index=False)
        controles[nom] = {'paniers_jan_sept': len(p)}
        print(nom, len(p), flush=True)
    (OUT/'09_EXPERIMENTS/INVENTORY_CONTROL.json').write_text(json.dumps(controles, indent=1))

if __name__ == '__main__':
    import traceback
    try: main()
    except Exception:
        (OUT/'CI_ERROR_LOG.txt').write_text(traceback.format_exc()); raise
