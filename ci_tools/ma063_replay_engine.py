#!/usr/bin/env python3
"""MA-063: rejeu parametre (une dimension a la fois autour de la
reference MA-058, qui reste la politique A inchangee). Meme
semantique que ma058_forced_entry_replay, parametres explicites."""
import numpy as np
REF = {'grid': 3.0, 'min_add_s': 300, 'max_pos': 10, 'edges': (1.6, 1.4, 0.3), 'hard': 35.0, 'age_s': 86400, 'ajouts': True}
def _edge(n, cfg): return cfg['edges'][0] if n == 1 else (cfg['edges'][1] if n <= 3 else cfg['edges'][2])
def rejouer_p(bid, ask, tsec, temps, i0, s, cfg):
    pos = [float(ask[i0] if s > 0 else bid[i0])]; dernier = tsec[i0]; dd = 0.0; log = [('OPEN', temps[i0], pos[0], 1)]
    fin = min(len(bid) - 1, i0 + cfg['age_s'] // 5 + 2); motif = 'FIN_DONNEES'; i = i0
    for i in range(i0 + 1, fin + 1):
        pxs = bid[i] if s > 0 else ask[i]; pm = float(np.mean(pos))
        dd = min(dd, sum(s * (pxs - p) for p in pos) * 0.01)
        if cfg['hard'] is not None and -s * (pxs - pm) >= cfg['hard']: motif = 'HARD_STOP'; break
        if tsec[i] - tsec[i0] >= cfg['age_s']: motif = 'AGE_MAX'; break
        if s * (pxs - pm) >= _edge(len(pos), cfg): motif = 'TARGET'; break
        if cfg['ajouts'] and len(pos) < cfg['max_pos']:
            px_in = ask[i] if s > 0 else bid[i]; ec = (pos[-1] - px_in) if s > 0 else (px_in - pos[-1])
            if ec >= cfg['grid'] and tsec[i] - dernier >= cfg['min_add_s']:
                pos.append(float(px_in)); dernier = tsec[i]; log.append(('ADD', temps[i], float(px_in), len(pos)))
    pxs = bid[i] if s > 0 else ask[i]; pm = float(np.mean(pos))
    pnl = sum(s * (pxs - p) for p in pos) * 0.01
    log.append(('EXIT_' + motif, temps[i], float(pxs), len(pos)))
    return {'debut': temps[i0], 'fin': temps[i], 'n_positions': len(pos), 'prix_moyen': pm,
            'pnl_usd_lot001': float(pnl), 'pnl_par_unite': float(pnl / (len(pos) * 0.01)),
            'max_floating_dd_usd': float(dd), 'motif': motif, 'duree_min': (tsec[i] - tsec[i0]) / 60}, log
