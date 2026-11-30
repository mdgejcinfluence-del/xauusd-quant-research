#!/usr/bin/env python3
"""MA-048 etape H: robustesse proxy Dukascopy - rapport documentaire.
Les journées Dukascopy collectees (MA-037) ne sont pas HFM: ce script
se borne a rappeler le cadre et le modele de spread calibre HFM
(median 0,34 USD); aucun nouveau backtest long terme n'est lance sur
deux mois de ticks."""
import pathlib
pathlib.Path('docs/checkpoints/MA_048/proxy_long_horizon_robustness.md').write_text(
"# Robustesse hors periode HFM tick (proxy Dukascopy)\n"
"Dukascopy n'est pas HFM: ecart de prix median mesure en MA-043 de 0,97 USD avec le statement. "
"Le spread HFM reel mesure en MA-048 est quasi constant (median 0,34 USD, p99 0,45), ce qui fournit un modele de cout "
"calibre pour d'eventuels tests proxy, mais deux mois de ticks ne prouvent aucune robustesse long terme et le trigger "
"reste partiellement identifie: lancer un backtest 2010-2019 du moteur experimental sur proxy testerait surtout le proxy. "
"Recommandation: ne pas etendre au-dela de la periode HFM tant que le trigger n'est pas confirme; tout test proxy futur "
"devra utiliser spread 0,34 USD + slippage stresse et etre presente comme detection de regimes dangereux, jamais comme reproduction.")
print('rapport proxy ecrit')
