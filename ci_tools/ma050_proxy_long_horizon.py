#!/usr/bin/env python3
"""MA-050: proxy long horizon — non execute si le signal echoue HFM."""
import pathlib
pathlib.Path('docs/checkpoints/MA_050/proxy_long_horizon_report.md').write_text(
"# Proxy long horizon Dukascopy (MA-050)\nNon execute: le test proxy n'a de sens que si le signal passe la validation HFM tick (voir SIGNAL_VERDICT.csv). Dukascopy n'est pas HFM: proxy only, not proof of HFM performance. Si la Couche A echoue, backtester le signal sur 2010-2019 reviendrait a chercher un regime ou il marche — exactement la sur-optimisation interdite par le protocole.")
print('rapport proxy ecrit')
