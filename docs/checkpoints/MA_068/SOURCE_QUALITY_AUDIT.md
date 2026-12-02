# Audit qualite des sources
Externe Dukascopy: bid/ask reels par tick, couverture
quotidienne irreguliere (heures manquantes journalisees,
ecarts >300 s comptes dans l'inventaire d'origine), spread
propre median 0,70 sur le chevauchement — superieur au spread
HFM (0,34): les deux flux ne sont pas interchangeables, d'ou
la reconstruction R1 sur le seul mid externe. HFM: flux de
reference sept.-nov. 2026 deja audite (MA-048). Anomalie
majeure detectee et corrigee pendant la mission: (1) unite
d'index ms contre ns (piege pandas 3) qui vidait les rejeux —
corrige dans le pipeline, moteurs geles intacts; (2) decalage
de fuseau serveur HFM de -3 h par rapport a l'UTC, MESURE par
correlation (jamais suppose). Aucune donnee fabriquee.