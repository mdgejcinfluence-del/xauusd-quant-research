# Rapport final de reconstruction iroharo (MA-047)

## 1. Executive summary
La mecanique de la strategie est identifiee et validee; le trigger
initial est partiellement identifie; sa selectivite complete n'est
pas identifiable avec les donnees M1 OHLC actuelles. La meilleure
reconstruction exploitable est MA-043 (mecanique) + MA-045
(trigger partiellement confirme).

## 2. Data used
DetailedStatement.htm (374 positions, 30 sept.-27 nov. 2026, compte
HFM suiveur en copie proportionnelle — MA-040/041); XAUUSDc1.csv
(66 124 bougies M1 HFM, alignees a decalage zero, 97,6% des prix
dans leur bougie — MA-045); dossiers MA-043 a MA-046.

## 3. Timeline of missions MA-043 to MA-046
MA-043 (94e5a95): reconstruction des 188 paniers et mecanique DCA
validee. MA-044 (451afa3): trigger candidat sur-extension +
retournement engage, estime non confirme sur proxy Dukascopy.
MA-045 (61b4e57): confirmation partielle sur HFM M1 reel (Cas B).
MA-046 (0354630): prix evenementiel = raffinement mineur; machine
d'etat de swing rejetee; limite M1 atteinte (Cas B/C).

## 4. Confirmed mechanics
Paniers par (XAUUSDc, flux T, sens) sans fusion; grille ~3 USD;
delai median ~5 min; max ~10 positions; fermeture groupee au prix
moyen pondere; edge de sortie decroissant (1,7/1,5/0,35 USD
deduits); aucun SL/TP broker observe.

## 5. Partially confirmed trigger
Sur-extension vs EMA20 + retournement 3m deja engage dans le sens
du trade: 81,9% des 188 entrees (85,6% au prix evenementiel).
Trigger MA-045 fige: recall validation novembre 0,725, erreur
mediane 131 s, faux positifs -64,3% vs baseline — mais
developpement 0,536 et moteur complet a 3,46x trop de paniers.

## 6. Rejected hypotheses
Filtres simples de MA-044 (session, seuils durs, spread, vol:
aucun pouvoir discriminant); regle de ralentissement; prix
evenementiel comme mecanisme cache (gain marginal seulement);
machine d'etat de swing MA-046 (faux signaux non reduits, ratio
~8 contre objectif 1,75); re-entry rapide de T3 (13,6% < 15 min).

## 7. Remaining unknowns
Le filtre de selectivite initial exact; le seuil reel de
sur-extension (plus souple que les seuils herites); le role de la
microstructure tick/spread; la semantique exacte des lettres T;
les parametres internes de l'EA maitre (inobservables depuis le
compte suiveur).

## 8. Final reconstructed strategy
XAUUSDc Inventory DCA Mean-Reversion: voir la fiche
iroharo_strategy_final_card.md et le pseudo-code final. Reference
gelee: iroharo_engine_reference_config.yaml.

## 9. Why full exact trigger cannot be identified from M1 OHLC
Les premieres entrees tombent a la seconde ~4 de leur minute; la
bougie M1 ne montre ni l'ordre intra-minute des prix, ni le spread,
ni le prix bid/ask d'execution. Des milliers d'excursions
remplissent les conditions documentees contre 188 paniers reels:
sans microstructure, tout filtre supplementaire fige sur ces
donnees serait de l'overfitting, pas une identification.

## 10. Data required for exact confirmation
Ticks bid/ask HFM XAUUSDc sept.-nov. 2026 avec horodatage
seconde/milliseconde; prix bid/ask a l'instant des ordres; logs
EA ou journal de signaux; parametres du robot; spread reel.
Detail: data_needed_for_exact_trigger.md.

## 11. Risks of the strategy
DCA mean-reversion sans SL broker observe = risque de queue
profond (paniers jusqu'a 10 positions, edges de sortie presque
nuls en profondeur); mecanique validee ne signifie pas rentabilite
demontree; ce dossier n'annonce aucune rentabilite.

## 12. No-live-trading disclaimer
Reconstruction de recherche uniquement. Aucun ordre reel, aucune
connexion broker, aucun deploiement de capital. Statut:
experimental_partial_reconstruction.

## 13. Final verdict
La mecanique d'iroharo est identifiee et validee. Le trigger
initial contient bien une composante de sur-extension et de
retournement engage. La selectivite complete du trigger n'est pas
identifiable avec les donnees M1 OHLC. La meilleure reconstruction
exploitable est MA-043 + MA-045. La strategie exacte complete
necessiterait les ticks bid/ask HFM ou les logs de l'EA.