# FAUSSES EXPANSIONS F1-F10 — définitions observables et rejets à tester
| Code | Phénomène | Signature observable en temps réel | Rejet candidat (hypothèse, à tester) | Données requises |
|---|---|---|---|---|
| F1 | Volatilité de session ordinaire | Expansion à heure fixe (ouverture/clôture) | Score désaisonnalisé sous le seuil -> pas un événement | Profil intraday (couche §saisonnalité) |
| F2 | Spike d'une bougie puis retour | 1 intervalle extrême, RV retombe dès l'intervalle suivant | Exiger persistance sur k intervalles avant EXPANSION (délai assumé) | RV 5 min |
| F3 | Élargissement du spread sans mouvement de prix | Spread bondit, prix médian quasi immobile | Mesurer l'expansion sur le prix médian, jamais sur bid ou ask seuls | Bid/ask |
| F4 | Choc d'annonce puis normalisation | Saut isolé, part de saut (RV-BV) dominante, retour partiel rapide | Classifier SAUT (BV) et attendre : pas de signal directionnel automatique | RV + BV |
| F5 | Cassure sans continuation | Dépassement d'un niveau puis stagnation | La couche directionnelle tranche (efficacité faible -> NO TRADE) | Prix + niveaux de référence |
| F6 | Volatilité bilatérale sans direction | RV élevée, efficacité directionnelle proche de 0 | Seuil d'efficacité directionnelle (préenregistré) | Rendements signés |
| F7 | Expansion déjà mature | L'essentiel du déplacement est fait au moment de la détection | Mesurer le déplacement déjà réalisé vs distribution historique des expansions complètes | Statistiques d'événements passés (étude) |
| F8 | Donnée pourrie (ticks manquants/doublons) | Intervalles vides, prix figés puis rattrapage | Contrôle qualité : événement invalidé si couverture ticks insuffisante | Journal de qualité des ticks |
| F9 | Gap de prix | Saut d'ouverture sans transactions intermédiaires | Classe SAUT : pas d'entrée sur le gap lui-même | Prix d'ouverture vs clôture veille |
| F10 | Statistiquement rare mais inexécutable | Spread/slippage conditionnels explosent pendant l'expansion | Porte de coût : mouvement net attendu < coût conditionnel estimé -> refus | Spread conditionnel par état |
Chaque rejet devra prouver, dans l'étude d'événements, qu'il retire
plus de faux départs que de vrais (précision/rappel mesurés), sinon
il est abandonné — pas conservé parce qu'il « semble prudent ».
