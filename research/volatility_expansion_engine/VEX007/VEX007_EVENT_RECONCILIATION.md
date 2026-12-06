# RÉCONCILIATION 1 049 DÉTECTIONS → 1 032 ÉVÉNEMENTS (vérifiable)
Chaque DETECTION (entrée en TRANSITION) se termine exactement
d'une des trois façons suivantes, comptées dans les journaux
de la relecture complète (STATE_CHANGE) :
| Issue de la détection | Nombre |
|---|---|
| TRANSITION → EXPANSION (événement émis) | 1032 |
| TRANSITION → NORMAL (non confirmée dans confirm_bars : faux départ) | 12 |
| TRANSITION → UNKNOWN (données/incertitude pendant la confirmation) | 5 |
| **Total détections** | **1049** |
1032 + 12 + 5 = 1049 ; événements émis = 1032. L'écart de 17 est
intégralement expliqué : 12 faux départs non confirmés et
5 confirmations interrompues par une protection. Aucune détection
ne disparaît sans trace : les trois issues sont journalisées.
