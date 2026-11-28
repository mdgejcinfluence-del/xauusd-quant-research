# Etat interne — investigation
Apres replication sur deux fenetres independantes (28 episodes alignes
au total), la conclusion se resserre: les composantes prix (repli
10-30min, retournement 3min, position sous les moyennes) sont reelles
et stables, mais laissent la grande majorite des configurations
equivalentes sans activation. Les familles restantes: (A) memoire
d indicateur (ex: franchissement de seuil RSI avec rearmement),
(B) compteur d occurrences, (C) sequence ordonnee stricte, (F) variable
non presente dans les prix Dukascopy (spread propre au broker du bot —
nos ticks sont Dukascopy, pas ceux de son broker: ecart documente des
le depart). Aucune signature ne departage A/B/C/F avec 28 episodes;
les presenter comme identifiees serait une fabrication.