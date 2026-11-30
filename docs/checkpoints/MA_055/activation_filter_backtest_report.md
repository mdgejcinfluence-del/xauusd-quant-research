# Backtest du filtre d'activation (validation proxy)
Always-on: expectancy -0,038 USD/cycle, PF 0,485, 7 hard stops,
drawdown -3,61 (249 cycles). Trend-only: pire (-0,045).
Session-only: -0,042. Volatility-only (percentile expansif dans
[0,2; 0,9], seuils de design): +0,020, PF 2,178, 2 hard stops,
58,6% d'activite — mais sur les jours de DESIGN le meme filtre
donne PF 0,282 et expectancy -0,084: le signe s'inverse entre
periodes. Combine: +0,009 (PF 1,291) en validation, echantillon
de design minuscule (12 cycles). Random meme frequence:
-0,026 (PF 0,744). Verdict selon les criteres: le filtre
volatilite bat le hasard et reduit les hard stops (-51% en
taux) sur la validation, mais il echoue au critere 'ne depend
pas d'une seule periode'. Classe: filtre de risque partiel,
pas un filtre exploitable (Cas B tire vers C).