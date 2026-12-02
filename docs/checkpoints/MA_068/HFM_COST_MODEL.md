# Modele de couts calibre HFM
Spread: distribution reelle HFM sept.-nov. 2026 par heure du
jour (hfm_spread_model.json): mediane globale 0,34; scenarios
central = mediane horaire, prudent = p75, defavorable = p95.
Le spread propre Dukascopy n'est jamais ajoute (R1 travaille
sur le mid externe: aucun double comptage).
COMMISSION_UNKNOWN. SWAP_UNKNOWN. (jamais inventes; les
couts presentes sont donc des minorants). Slippage: scenarios
additionnels preenregistres 0/0,005/0,01/0,02/0,05 USD par
position ponderee, appliques uniformement. Convention:
Net = PnL moteur sur bid/ask reconstruits - f x positions
ponderees.