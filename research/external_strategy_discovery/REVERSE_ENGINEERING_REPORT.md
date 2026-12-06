# RETRO-INGENIERIE — ce que le code fait vraiment (extraits)
## EXT-008 funding-rate-arbitrage (aoki-h-jp) — inspecte
Bibliotheque de DETECTION, pas de trading: `FundingRateArbitrage`
lit par API publique les funding rates de 6 bourses (Binance, Bybit,
OKX, Gate.io, CoinEx, Bitget) et les commissions, puis signale les
ecarts. Mecanisme economique reel: etre long le perp la ou le
funding est bas/negatif, short la ou il est haut, encaisser l ecart
toutes les 8h en restant delta-neutre. Risques non traites par le
code: base entre bourses, liquidation asymetrique, retrait/depot,
contrepartie bourse, slippage d entree/sortie. Securite: aucune
lecture de secret relevee dans le code inspecte (les cles seraient
fournies par l utilisateur via ccxt au runtime). Licence: fichier
LICENSE.md present (a verifier avant reutilisation).
## EXT-011 trading-ml-lab (MNQ) — inspecte
Pipeline Databento (.dbn payant) -> barres de volume 25k -> modele
primaire XGBoost -> meta-modele qui filtre (rejet ~68%), PurgedKFold
cite (bon point, Lopez de Prado). Resultats annonces: Sharpe 7,28,
PF 1,678 sur 2025-2026. Drapeaux rouges a la lecture: (1) 'Good
Hours' 0-3h et 5-8h ET = selection d heures vraisemblablement faite
APRES avoir vu les resultats; (2) seuil meta >=0,45 non justifie;
(3) Sharpe 7,28 sans couts detailles; (4) donnees et couts
Databento absents, modeles livres sans moyen de rejouer. Verdict:
methode interessante, preuve insuffisante.
## EXT-009 pairs-trading-backtest-system — inspecte
Selection d actifs, ecarts/cointegration, backtest + module 'temps
reel' Binance, wallet simule. C est le meme mecanisme que notre
campagne CLASSIQUES-123 (spread de paires rejete: non stationnaire
sur indices CFD). La version crypto ne change pas l hypothese.
## EXT-010 Market-Impact-Model — inspecte
Projet de cours (ATQS): `getImbalance.py` calcule un desequilibre
achats/ventes depuis des donnees de flux, regressions d impact.
Confirme que le mecanisme exige le sens agresseur des transactions,
que nos ticks de prix ne contiennent pas de facon fiable.
## Bibliotheques classiques (EXT-006/007) — lues
Dual Thrust (= variante d opening range: famille ORB fermee),
Londres Breakout (idem), RSI Pattern Recognition, MACD, Bollinger,
Heikin-Ashi: aucun mecanisme absent de nos 127 tests.
