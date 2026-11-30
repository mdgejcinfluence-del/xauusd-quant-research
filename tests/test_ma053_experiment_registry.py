import sys, json
sys.path.insert(0, 'ci_tools')
from ma053_experiment_registry import enregistrer, hash_config, compter

def test_registre_hash_et_comptage(tmp_path):
    p = tmp_path / 'reg.jsonl'
    t1 = enregistrer({'script': 'x.py', 'config': {'a': 1}, 'result_status': 'negative'}, chemin=p)
    t2 = enregistrer({'script': 'x.py', 'config': {'a': 2}, 'result_status': 'negative'}, chemin=p)
    assert t1 != t2 and compter(p)['essais'] == 2
    lignes = [json.loads(l) for l in p.read_text().splitlines()]
    assert lignes[0]['config_hash'] != lignes[1]['config_hash']
    assert hash_config({'a': 1}) == lignes[0]['config_hash']
