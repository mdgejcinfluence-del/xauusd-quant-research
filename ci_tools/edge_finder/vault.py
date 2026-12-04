"""Module 5 - Verrou: segment scelle lu UNE seule fois par hypothese.
Journal de chaque lecture. Une seconde tentative leve une erreur.
L'etat est hashe et journalise dans le registre du projet via callback."""
import hashlib, json
from pathlib import Path

ETAT_PATH = Path(__file__).with_name('vault_state.json')

def _lire():
    if ETAT_PATH.exists(): return json.loads(ETAT_PATH.read_text())
    return {'lectures': {}}

def ouvrir_verrou(hypothesis_id, instrument, bornes, empreinte_donnees):
    """Retourne un jeton de lecture unique. Toute relecture est refusee."""
    e = _lire()
    cle = f'{hypothesis_id}|{instrument}'
    if cle in e['lectures']:
        raise PermissionError(f'VERROU DEJA LU pour {cle} le {e["lectures"][cle]["quand"]}: relecture impossible')
    jeton = hashlib.sha256(f'{cle}|{empreinte_donnees}'.encode()).hexdigest()[:16]
    from datetime import datetime, timezone
    e['lectures'][cle] = {'quand': datetime.now(timezone.utc).isoformat(), 'bornes': list(bornes),
                          'empreinte': empreinte_donnees, 'jeton': jeton}
    ETAT_PATH.write_text(json.dumps(e, indent=1))
    return jeton

def deja_ouvert(hypothesis_id, instrument):
    return f'{hypothesis_id}|{instrument}' in _lire()['lectures']
