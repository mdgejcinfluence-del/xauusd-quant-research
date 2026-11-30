# Perdants du trader que le moteur ameliore (etape 7.2)
Le trader a 7 paniers perdants par unite. M1 les transforme
tous en gagnants (TRADER_LOSS_ENGINE_WIN: 7), M0 cinq sur sept.
Sur ces paniers, nos sorties au prix moyen + edge des les
premiers retracements coupent l'exposition bien avant que le
trader ne cloture a perte: le moteur gagne la ou le trader perd
precisement parce qu'il ne cherche pas le grand mouvement. Le
prix de cette discipline apparait ailleurs: il plafonne aussi
les gagnants (50 paniers ou le trader fait mieux).