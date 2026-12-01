#!/usr/bin/env python3
"""MA-067 garde-fou d'execution prospective. NE CONTIENT aucune
logique d'evaluation: il verifie seulement que les conditions
du protocole sont reunies. Tant que le manifeste scelle est
vide, il refuse toute execution. Usage: ... statut"""
import hashlib, json, pathlib, sys
MAN = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
PROTO = pathlib.Path('docs/checkpoints/MA_067/FROZEN_PARAMETERS.json')
ATTENDU = '5434d8e756fb60694dbe47e3927dde42da4c160f937cfb46fd4c49cf1a15a7ca'
def statut():
    n = sum(1 for _ in open(MAN)) if MAN.exists() else 0
    h = hashlib.sha256(PROTO.read_bytes()).hexdigest() if PROTO.exists() else 'ABSENT'
    print(f'fichiers scelles: {n} | hash protocole conforme: {h == ATTENDU}')
    if n == 0: print('EXECUTION REFUSEE: aucune donnee scellee. Validation NON executee (protocole MA-067).')
    elif h != ATTENDU: print('EXECUTION REFUSEE: hash du protocole non conforme.')
    else: print('Conditions reunies: evaluation a lancer selon PROSPECTIVE_PROTOCOL.md (procedure en 5 etapes).')
if __name__ == '__main__': statut()
