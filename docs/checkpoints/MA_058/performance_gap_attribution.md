# Attribution des ecarts (etape 6, post-hoc)
M1 au moins aussi bon que le trader sur 120 paniers; sortie
trop tot sur 61 (le moteur encaisse 1,6 des que possible, le
trader laisse courir certains gagnants: 50 paniers
TRADER_WIN_ENGINE_SMALLER_WIN); trop tard 6; stop trop serre 1
— mais ce cas unique est le pire du replay: T1-B-001, ou le
trader gagne +0,34/unite en tenant 10 positions pendant des
heures et ou le hard stop moteur realise -35,13/unite. M0:
118 au moins aussi bon, 44 trop tot, 18 trop tard, 7 stops.
Lecture: l'ecart moteur-trader ne vient ni des ajouts ni des
sorties ordinaires, mais de deux comportements extremes du
trader que nos regles figes interdisent: laisser courir plus
loin certains gagnants, et traverser sans stop des drawdowns
que notre hard stop coupe.