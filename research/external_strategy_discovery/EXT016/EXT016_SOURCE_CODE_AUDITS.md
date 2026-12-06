# AUDITS DE CODE (lecture seule, aucun code externe exécuté)
## EXT-017 VPIN (yt-feng/VPIN) — notebook + dataset
Implémentation de l'indicateur VPIN (Easley, López de Prado, O'Hara) :
découpage en seaux de volume égal, classement bulk-volume des
trades, déséquilibre moyen. C'est une MESURE de toxicité/régime, pas
une stratégie : aucun PnL annoncé, rien à « reproduire » en trading.
Donnée critique : le sens agresseur ou la règle de classement —
absent de nos ticks prix. GATE 1 passée (mécanisme clair, licence à
vérifier), GATE 2 sans objet, bloqué données (GATE 4 impossible).
## EXT-018 py-market-profile (bfolkens) — bibliothèque BSD
Calcule POC/VAH/VAL depuis un DataFrame OHLCV. Code simple et propre.
Outil validé comme CALCUL ; ne dit rien sur la qualité de la donnée
d'entrée — ETUDE-VOLUME-001 a déjà tranché pour le tick volume CFD.
## EXT-019 nq-strategy-builder (nessos666) — framework
Générateur/backtesteur de stratégies NQ de type ICT (blocs, YAML,
documentation fournie). Risque principal lu dans l'architecture :
c'est une machine à variantes — chaque stratégie générée consomme
du compteur de multiplicité ; sans stratégie nommée, paramètres
figés et préenregistrement, tout résultat sortant de ce framework
est de la sélection. Non reproduit : aucun edge individuel documenté.
## EXT-020 CVD EarnForex — indicateur MQL5
Delta cumulé calculé sur le tick volume MT5. Indicateur propre,
natif MT5 — mais sa matière première est exactement celle
qu'ETUDE-VOLUME-001 a jugée PARTIELLE : utilisable en forme
grossière, pas en niveaux fins.
