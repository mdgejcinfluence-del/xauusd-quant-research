import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ma053_triple_barrier_labeler import etiqueter_evenement

def grille(n=120, pas=0.0):
    temps = pd.date_range('2026-09-24 08:00', periods=n, freq='1s').to_numpy()
    mid = 4000 + pas * np.arange(n)
    return mid - 0.17, mid + 0.17, temps

def test_buy_entree_ask_sortie_bid_tp():
    bid, ask, temps = grille(pas=0.05)
    r = etiqueter_evenement(temps[0], 'buy', bid, ask, temps, tp_usd=1.0, sl_usd=2.0, vertical_s=60)
    assert r['entry_price'] == ask[0] and r['label'] == 1 and r['label_reason'] == 'take_profit'
    assert r['exit_price'] <= bid[0] + 5  # sortie sur Bid
    assert r['label_start_ts'] == r['entry_ts'] and r['label_end_ts'] == r['exit_ts']
    assert r['mfe_usd'] >= 1.0 and r['mae_usd'] <= 0.4

def test_sell_entree_bid_sortie_ask_sl():
    bid, ask, temps = grille(pas=0.05)
    r = etiqueter_evenement(temps[0], 'sell', bid, ask, temps, tp_usd=1.0, sl_usd=0.5, vertical_s=60)
    assert r['entry_price'] == bid[0] and r['label'] == -1  # le prix monte: SL touche
    assert r['mae_usd'] <= -0.5

def test_vertical_barrier_label_0():
    bid, ask, temps = grille(pas=0.0)
    r = etiqueter_evenement(temps[0], 'buy', bid, ask, temps, tp_usd=5.0, sl_usd=5.0, vertical_s=30)
    assert r['label'] == 0 and r['time_to_exit_seconds'] == 30
