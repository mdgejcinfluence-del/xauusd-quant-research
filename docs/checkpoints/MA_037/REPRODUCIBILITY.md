# Reproductibilite MA-037
Collecte: ci_tools/edge02_dukascopy.py (sequentielle, manifeste de
reprise) en CI, run 46287017412, commit CI b5851dc. Evaluation:
ci_tools/ma037_eval.py; resultats bruts PANIERS_MA037_*.csv,
MA037_SUMMARY.json, DRIFT_EPISODES.csv, DATA_CONTROL_MA037.csv.
Incident documente: trois runs CI perdus par absence de
'permissions: contents: write' (token en lecture seule) et par un
telechargement d artefact bloque par le pare-feu du sandbox; cause
racine corrigee et consignee. Registre seq610-611.