# Schema du ledger financier
Registre panier: panier_id, debut/fin, direction, n_positions,
volume_total, prix_moyen/premier/dernier, prix_liquidation_implicite,
motif (cible/stop/censure/sortie), duree, pnl_bp, dd_bp, pnl_brut_usd,
couts (spread inclus aux prix; slippage/commission/swap explicites),
pnl_net_realise_usd (0 si ouvert), categorie, statuts final et de
certification. Comptes (replay ma039_evaluate): Balance = capital +
realise net (depots/retraits: aucun dans la simulation, declares
tels); Equity = Balance + flottant (approche par dd_bp du panier au
volume courant, documentee comme approximation); marge = volume x
prix / 200. Un ouvert n est jamais compte comme ferme.