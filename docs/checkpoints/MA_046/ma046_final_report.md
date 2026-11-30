# MA-046 — Conclusion B/C: limite des donnees M1 atteinte pour la selectivite
Reponses aux trois parties. (1) Prix evenementiel: les taux
s'ameliorent marginalement (extension 59,6% contre 58,0%;
retournement 85,6% contre 81,9%) et 31 des 70 entrees manquees
deviennent mieux decrites — mais la majorite des manquees n'a
pas la sur-extension requise meme au prix d'entree: l'hypothese
du mauvais instant de mesure est partiellement vraie, pas
l'explication principale. (2) Machine d'etat de swing: rejetee
sur ses propres criteres (faux signaux non reduits, ratio ~8),
malgre un recall d'octobre mecaniquement gonfle par la frequence
de declenchement. (3) Flux: pas de regle de re-entry rapide chez
T3 (13,6% < 15 min); seconde mediane d'entree de 4 s, compatible
avec une decision sur cloture M1.
Verdict: Cas B pour les composantes (le retournement engage et
la sur-extension restent les deux composantes etablies du
declenchement; le prix evenementiel est un raffinement mineur),
Cas C pour la selectivite complete: avec des bougies M1 OHLC
sans bid/ask, la rarete reelle des paniers (188 contre des
milliers d'excursions qualifiables) n'est pas reproductible.
Donnees necessaires: ticks bid/ask HFM XAUUSDc sur
septembre-novembre 2026 ou logs de signal de l'EA. Conformement
a la mission, la recherche sur le trigger s'arrete ici: la
mecanique MA-043 est validee, le trigger MA-045 partiellement
confirme est conserve tel quel, le candidat v2 est rejete et
archive.