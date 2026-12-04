"""Module 6 - Rapport automatique: tableau unique, verdicts, effet
minimal detectable (MDE) selon la quantite de donnees, tests consommes."""
import numpy as np
from scipy import stats

def effet_minimal_detectable(ecart_type, n, alpha=0.05, puissance=0.80):
    """En unites de l'ecart-type fourni (ex: R par trade)."""
    if n < 10: return None
    return float((stats.norm.ppf(1 - alpha) + stats.norm.ppf(puissance)) * ecart_type / np.sqrt(n))

def tableau(lignes, chemin_sortie, titre='edge_finder - rapport'):
    """lignes: dicts avec cles signal, marche, n, effet_brut_bp, cout_base_bp,
    sharpe_1x, p, p_bonferroni_ok, dsr, filtre_2x, verdict."""
    md = [f'# {titre}', '',
          '| Signal | Marche | n | Effet brut (bp/j) | Cout 1x/2x/3x: Sharpe | p | DSR | Filtre 2x | Verdict |',
          '|---|---|---|---|---|---|---|---|---|']
    for l in lignes:
        md.append('| {signal} | {marche} | {n} | {effet} | {sharpes} | {p} | {dsr} | {f2x} | {verdict} |'.format(
            signal=l['signal'], marche=l['marche'], n=l['n'], effet=l.get('effet_brut_bp', 'n/d'),
            sharpes=l.get('sharpes_couts', 'n/d'), p=l.get('p', 'n/d'), dsr=l.get('dsr', 'n/d'),
            f2x='OUI' if l.get('filtre_2x') else 'non', verdict=l['verdict']))
    md += ['', 'Verdicts possibles: SURVIT (a confirmer sur validation puis verrou) / REJETE / INSUFFISANT (puissance).',
           'Aucun verdict ne vaut validation: forward demo requis apres le verrou.']
    with open(chemin_sortie, 'w') as f: f.write('\n'.join(md))
    return chemin_sortie
