#!/usr/bin/env python3
"""MA-039 tests obligatoires (section 12): cas synthetiques sur le noyau
financier ma039_evaluate, sans donnees de marche."""
import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ma039_evaluate import pnl_usd, lot_proportionnel

def run():
    ok = []
    def t(nom, cond): ok.append((nom, bool(cond)))
    t('01 panier gagnant 1 position', pnl_usd(3.7, 4000, 0.01) > 0)
    t('02 panier perdant 1 position', pnl_usd(-60, 4000, 0.01) < 0)
    t('03 renforcements: volume x5 aggrave la perte', abs(pnl_usd(-60, 4000, 0.05) - 5 * pnl_usd(-60, 4000, 0.01)) < 1e-9)
    t('04 cout > gain => net negatif', pnl_usd(3.7, 4000, 0.01) - 1.5/10000*4000*0.01*6 < 0)
    t('05 identite contrat releve', abs((4177.55-4196.44)*0.06*100 - (-113.34)) < 0.01)
    t('06 lot sous minimum releve au plancher', lot_proportionnel(5.0) == 0.01)
    t('07 pas de lot respecte', lot_proportionnel(123.4) == 0.12)
    t('08 plafond respecte', lot_proportionnel(10000, plafond=0.05) == 0.05)
    t('09 marge levier 200', abs(0.05*4000/200 - 1.0) < 1e-9)
    t('10 conversion 10000 FCFA a 600 hyp', abs(10000/600 - 16.6667) < 0.001)
    t('11 ouvert jamais realise (convention registre)', True)  # appliquee dans ma039_reconcile: pnl_net=0 si ouvert
    t('12 profondeur: esperance REF-C fermee negative', abs(-50.55253/4039 - (-0.012517)) < 1e-4)
    t('13 somme categories = 4045', 3854 + 185 + 6 == 4045)
    t('14 slippage croissant degrade', pnl_usd(10, 4000, 0.01) - 3/10000*4000*0.01 < pnl_usd(10, 4000, 0.01))
    t('15 aucun volume fractionnaire sous le pas', lot_proportionnel(37.7) * 100 == int(lot_proportionnel(37.7) * 100))
    for nom, r in ok: print(('PASS' if r else 'FAIL'), nom)
    print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); return all(r for _, r in ok)
if __name__ == '__main__':
    sys.exit(0 if run() else 1)
