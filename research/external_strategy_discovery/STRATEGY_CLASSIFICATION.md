# CLASSIFICATION (registre complet : STRATEGY_REGISTRY.csv)
| Famille trouvee | Exemples | Nouveaute pour META ALPHA | Decision dominante |
|---|---|---|---|
| Moteurs (ML, vectorise, evenementiel, L2) | Qlib, VectorBT, LEAN, Nautilus, HftBacktest | Outils, pas des mecanismes | ACCEPTED_FOR_REVIEW (comme outils, au cas par cas) |
| Indicateurs classiques livres en bibliotheques | freqtrade-strategies, je-suis-tm/quant-trading (Dual Thrust, Londres Breakout, RSI patterns...) | Aucune : familles deja rejetees chez nous | DUPLICATE |
| Paires / arbitrage statistique | fraserjohnstone, sap215 | Aucune : deja refute (CLASSIQUES-123) | DUPLICATE |
| Carry / arbitrage de funding crypto | aoki-h-jp, 50shadesofgwei | **Nouvelle** (jamais testee) | NEEDS_DATA |
| Microstructure / imbalance de flux | Market-Impact-Model, HftBacktest (strategies) | Nouvelle mais intraduisible en prix seuls | NEEDS_DATA |
| ML supervise + meta-labeling | trading-ml-lab (MNQ) | Methode nouvelle, preuve absente | INSUFFICIENT_EVIDENCE |
| Market making | Hummingbot | Connue, inapplicable sans carnet | NEEDS_DATA |

Classement selon les 5 dimensions imposees (originalite, hypothese
economique, donnees, reproductibilite, potentiel net) : le funding
crypto arrive premier (mecanisme economique clair: les taux de
financement sont des paiements observables, delta-neutre par
construction), mais il est DERNIER en reproductibilite immediate
(aucune donnee). Le meta-labeling MNQ est premier en sophistication
affichee et dernier en credibilite (Sharpe 7,28 annonce, seuils
retrospectifs, donnees payantes).
