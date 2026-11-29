# Modele economique de TRADER_003 (etat des preuves)
Ce que le bot fait economiquement: apres un repli contraire de
10-30min, il prend position contre le mouvement (il absorbe
l inventaire des vendeurs apres une baisse, des acheteurs apres une
hausse), moyenne a pas fixe de 7,8bp si le prix continue contre lui,
et revend l ensemble des que le prix moyen du panier offre +3,7bp.
Remuneration capturee: le retour partiel du prix vers sa zone
d avant-repli, repete ~3 fois par jour a taille proportionnelle au
capital. Risque accepte: porter un inventaire contrarien sans stop
pendant que la derive continue (excursion reelle observee 69,7bp;
queue simulee bien superieure). Pourquoi cette remuneration existe:
les replis courts de l or surreagissent frequemment (flux d execution,
stops, ajustements) et se resorbent — le bot est paye pour fournir de
l immediat a ces flux et porter le risque qu ils ne se resorbent pas.
Statut: MECANISME ECONOMIQUE LE MIEUX ETAYE (composantes mesurees sur
le bot reel et mecanique rentable sur fenetre certifiee), sans preuve
que le bot soit un market maker ni qu il exploite un flux identifie:
ces qualifications restent des hypotheses (voir hypotheses
concurrentes dans MARKET_CIRCUMSTANCES_ANALYSIS).