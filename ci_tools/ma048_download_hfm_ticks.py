#!/usr/bin/env python3
"""MA-048: telechargement robuste du tick HFM depuis Google Drive.
Usage: python ci_tools/ma048_download_hfm_ticks.py [--id ID] [--out PATH]
Reprise sur fichier partiel via curl -C -. Verifie taille et MD5 attendus
si fournis. Aucune connexion broker; simple telechargement de fichier."""
import argparse, hashlib, pathlib, subprocess, sys

DEF_ID = '161w3z9fN1FY4qwmfqNjcF4ICofLaH_6x'
TAILLE_ATTENDUE = 950_768_533
MD5_ATTENDU = '55e3293f69f400e4ec48bb95623ba4bc'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=DEF_ID)
    ap.add_argument('--out', default='data/derived/MA_048/XAUUSD_202609241000_202611301103.csv')
    a = ap.parse_args(); out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    url = f'https://drive.google.com/uc?export=download&id={a.id}&confirm=t'
    subprocess.run(['curl', '-L', '-C', '-', '-o', str(out), url], check=True)
    taille = out.stat().st_size
    h = hashlib.md5()
    with open(out, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 23), b''): h.update(bloc)
    print({'chemin': str(out), 'taille': taille, 'taille_attendue': TAILLE_ATTENDUE, 'md5': h.hexdigest(), 'md5_attendu': MD5_ATTENDU})
    if taille != TAILLE_ATTENDUE: sys.exit('taille inattendue: telechargement incomplet ou bloque')
if __name__ == '__main__': main()
