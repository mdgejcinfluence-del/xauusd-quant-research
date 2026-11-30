#!/usr/bin/env python3
"""MA-054: modele de couts calibre HFM (depuis MA-048, deja mesure)."""
COST_MODEL = {'spread_median_usd': 0.34, 'spread_p75_usd': 0.36, 'spread_p99_usd': 0.45,
              'source': 'MA-048 VALIDATION_KERNEL.json (21 142 571 ticks, ffill separe)',
              'slippage_stress_usd': [0.0, 0.05, 0.10], 'spread_choc': [1.25, 1.5], 'commission_usd': 0.0}
if __name__ == '__main__': print(COST_MODEL)
