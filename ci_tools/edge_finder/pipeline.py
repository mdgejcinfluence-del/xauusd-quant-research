"""Orchestrateur edge_finder: enchaine les 6 modules dans l'ordre impose.
1 donnees (decoupe figee, registre) -> 2 signal (bibliotheque fermee,
compteur consomme AVANT calcul) -> 3 evaluateur couts 1x/2x/3x + filtre 2x
-> 4 faux positifs (Bonferroni/FDR/DSR/White/hasard) -> 5 verrou (lecture
unique journalisee, seulement pour une hypothese nommee) -> 6 rapport.
Le segment 'recherche' sert a explorer, 'validation' a confirmer une fois,
'verrou' une seule fois par hypothese via vault.ouvrir_verrou."""
from . import data as D, signals as S, evaluator as E, multiplicity as M, report as R

def explorer(df_prix, signal_id, marche, cout_base_bp, colonne_prix='c'):
    """A n'utiliser que sur le segment RECHERCHE ou VALIDATION (jamais le verrou)."""
    numero = M.consommer(f'{signal_id}@{marche}', 'exploration edge_finder')
    sig = S.obtenir(signal_id)
    if not S.verifier_aucun_futur(sig['gen'], df_prix):
        raise PermissionError(f'{signal_id}: FUITE detectee (le signal regarde le futur), refuse')
    positions = sig['gen'](df_prix)
    if positions is None: raise ValueError(f'{signal_id}: donnees requises absentes (carry?)')
    ev = E.evaluer_avec_couts(df_prix[colonne_prix], positions, cout_base_bp)
    b1 = ev['par_cout']['1x']
    dsr = M.deflated_sharpe(b1.get('sharpe', 0), b1.get('n', 0), M.total()) if b1.get('valide') else 0.0
    verdict = 'REJETE'
    if ev['filtre_2x'] and b1.get('valide') and b1.get('p', 1) < M.seuil_bonferroni() and dsr > 0.95:
        verdict = 'SURVIT'
    return {'numero_test': numero, 'signal': signal_id, 'marche': marche,
            'evaluation': ev, 'dsr': round(dsr, 3), 'seuil_bonferroni': M.seuil_bonferroni(), 'verdict': verdict}
