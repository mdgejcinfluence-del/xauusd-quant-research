# IC001_MARKET_MICROSTRUCTURE — mécanismes, observabilité réelle
| Mécanisme | Effet théorique | Observable sur nos données ? |
|---|---|---|
| Flux agresseur signé (market orders) | Distingue information/liquidité | NON — pas de tick signé, pas de trades CFD identifiés |
| Imbalance carnet (bid/ask queue) | Pression courte | NON — aucun carnet |
| Consommation de liquidité | Spread/depth qui s'évaporent | PARTIEL — spread M1 observé, profondeur jamais |
| Absorption (volume sans progrès) | Épuisement d'un camp | NON proprement (pas de volume réel) ; proxy prix seul = hypothèse, pas mesure |
| Impact de prix (Kyle λ) | Persistance si informationnel | NON directement ; seulement sa conséquence prix, ambiguë |
| Spread post-impulsion | Coût réel au moment d'agir | OUI — bid/ask M1, mesuré (VEX-004, FA-002) |
| Slippage en impulsion | Glissement d'exécution | NON mesuré ; scénarios étiquetés seulement |
Conclusion de conception : le moteur IC ne pourra qualifier une
impulsion que par des PROPRIÉTÉS DU TRAJET DE PRIX (déplacement,
efficacité, vitesse, tenue post-impulsion) et le spread. Toute
prétention à « voir l'order flow » sur ce flux serait fabriquée.
Le tick volume CFD, s'il était exploité un jour, resterait un PARTIEL
déclaré (conclusion ETUDE-VOLUME/FA-001 inchangée) — hors définitions IC.
