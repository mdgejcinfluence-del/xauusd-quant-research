# Triple-Barrier Labeling — design (prix executables)
Entree: BUY au Ask, sortie au Bid; SELL au Bid, sortie au Ask
(herite, teste en MA-048/050/051). Barrieres horizontales:
TP/SL en USD, deux profils preenregistres seulement —
(1,6 / 2,5) et (1,2 / 1,8) — ou variantes ajustees par la
volatilite realisee 15 min (multiplicateur fige, jamais optimise
sur validation). Barriere verticale: 15 minutes. Labels: +1 si
TP touchee en premier (prix executable), -1 si SL, 0 si
expiration verticale; champs: net_pnl (apres slippage parametre),
return_per_risk, time_to_barrier, mfe, mae, label_start_ts,
label_end_ts (intervalles indispensables a la purge). Le module
existant ma050_label_signal_outcomes fournit le premier-touche
et le timeout: il manque mfe/mae, les labels formalises et les
intervalles — extension, pas reecriture. Aucune barriere ne sera
choisie en regardant novembre.