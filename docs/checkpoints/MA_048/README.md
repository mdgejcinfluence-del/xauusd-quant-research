# MA-048 — Ticks HFM bid/ask: etat d'avancement
BLOCAGE D'ACCES (seq636): le fichier Drive fait 950 768 533 octets
(MD5 55e3293f69f400e4ec48bb95623ba4bc, confirme via le connecteur
Google Drive). Le connecteur refuse les fichiers > 100 Mio et
l'acces reseau direct a drive.google.com est bloque dans ce
sandbox (TLS refuse, liste blanche github/pypi/npm uniquement).
Scripts prets: ci_tools/ma048_download_hfm_ticks.py (reprise curl,
verification taille/MD5) et ci_tools/ma048_normalize_hfm_ticks.py
(streaming par chunks, Bid/Ask nullable, tri, forward-fill separe,
spread/mid calcules seulement apres ffill — teste sur echantillon
synthetique). Livraison demandee: fichier decouper en morceaux
<= 100 Mio (upload direct dans la conversation ou fichiers Drive
separes), par exemple un fichier par semaine (~14 Mo/jour observe).
Des reception: etapes A a H de l'instruction, sans changement de
protocole (split dev sept.-oct. / validation nov. gele).
