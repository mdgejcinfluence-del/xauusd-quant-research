#!/usr/bin/env python3
"""TRADER-003 Phase 1 (seq549): ingestion + certification de DetailedStatement.htm.
Extraction ligne a ligne; aucune valeur inventee (absent -> null); USC conserve;
numero de compte et nom du titulaire JAMAIS ecrits dans les artefacts du depot.
Source originale: conservee hors depot par le fondateur; SHA-256 consigne ici."""
import hashlib, json, pathlib, re, sys
from collections import Counter

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/arena-coding-uploads/DetailedStatement.htm')
OUT = pathlib.Path('docs/checkpoints/TRADER_003'); OUT.mkdir(parents=True, exist_ok=True)
COLS = ['ticket', 'open_time', 'type', 'size', 'item', 'open_price', 'sl', 'tp',
        'close_time', 'close_price', 'commission', 'taxes', 'swap', 'profit']

def cells(r):
    return [re.sub(r'<[^>]+>|\s+', ' ', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S | re.I)]

def num(x):
    try: return float(str(x).replace(' ', '').replace(',', ''))
    except Exception: return None

def main():
    raw_b = SRC.read_bytes()
    sha = hashlib.sha256(raw_b).hexdigest()
    raw = raw_b.decode('utf-8', errors='ignore')
    rows = [cells(r) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, re.S | re.I)]
    trades, balances, other = [], [], []
    for c in rows:
        if len(c) == 14 and c[2] in ('buy', 'sell'):
            t = dict(zip(COLS, c))
            for k in ('size', 'open_price', 'sl', 'tp', 'close_price', 'commission', 'taxes', 'swap', 'profit'):
                t[k] = num(t[k])
            t['ticket'] = int(t['ticket'])
            trades.append(t)
        elif len(c) >= 2 and c[2] == 'balance' if len(c) > 2 else False:
            balances.append(c)
        elif c and c[0] and not c[0].startswith(('Ticket', 'Account', 'Closed', 'Open', 'Summary', 'A/C')):
            other.append(c)
    # statistiques du releve lui-meme (section resume si presente)
    txt = re.sub(r'<[^>]+>', ' ', raw)
    def find(label):
        m = re.search(label + r'[^0-9\-]*(-?[0-9][0-9 ]*\.[0-9]{2})', txt)
        return num(m.group(1)) if m else None
    import csv
    with open(OUT / 'trades_certified.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(trades)
    wins = [t for t in trades if t['profit'] is not None and t['profit'] > 0]
    losses = [t for t in trades if t['profit'] is not None and t['profit'] < 0]
    cert = {
      'source_sha256': sha, 'source_bytes': len(raw_b), 'devise_compte': 'USC (jamais converti en USD)',
      'n_operations_cloturees_extraites': len(trades),
      'buy': sum(1 for t in trades if t['type'] == 'buy'), 'sell': sum(1 for t in trades if t['type'] == 'sell'),
      'gagnantes': len(wins), 'perdantes': len(losses), 'nulles': len(trades) - len(wins) - len(losses),
      'profit_total_extrait_usc': round(sum(t['profit'] or 0 for t in trades), 2),
      'tickets_uniques': len({t['ticket'] for t in trades}), 'doublons_tickets': len(trades) - len({t['ticket'] for t in trades}),
      'champs_manquants': {k: sum(1 for t in trades if t.get(k) is None) for k in COLS},
      'symboles': dict(Counter(t['item'] for t in trades)),
      'periode': [min(t['open_time'] for t in trades), max(t['close_time'] for t in trades)],
      'chronologie_ouverture_stricte': all(trades[i]['open_time'] <= trades[i+1]['open_time'] for i in range(len(trades)-1)),
      'sl_nuls': sum(1 for t in trades if t['sl'] == 0.0), 'tp_nuls': sum(1 for t in trades if t['tp'] == 0.0),
      'resume_du_releve': {'closed_profit_loss': find(r'Closed P/L'), 'total_trades': find(r'Total Trades'),
                           'profitable_trades': find(r'Profitable trades'), 'loss_trades': find(r'Loss trades')},
      'lignes_balance_non_trading': len(balances),
      'limites': ["positions encore ouvertes: absentes par construction d'un releve d'operations cloturees (a verifier: section Open Transactions)",
                  "fuseau du serveur MT4 non indique dans le releve: UNKNOWN, aucun decalage suppose",
                  "numero de compte et nom du titulaire exclus de tous les artefacts (protection, seq549)"],
      'integrite': 'copie originale conservee par le fondateur; empreinte ci-dessus permet la verification'}
    (OUT / 'DATA_CERTIFICATION.json').write_text(json.dumps(cert, indent=1, ensure_ascii=False))
    print(json.dumps(cert, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
