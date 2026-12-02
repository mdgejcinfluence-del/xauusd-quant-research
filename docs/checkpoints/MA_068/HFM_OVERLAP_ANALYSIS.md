# Chevauchement externe/HFM (24-30 sept. 2026, 370 560 s communes)
Decalage horaire mesure: -3 h (le serveur HFM affiche UTC+3
sur cette fenetre); apres alignement, correlation des
rendements 1 min = 0,575 au lag 0 (meilleur lag minute: 0).
Volatilite 1 min comparable (ext 0,000331; HFM 0,000350).
Spread median: externe 0,70 contre HFM 0,34. Les ecarts de
niveau mid du fichier overlap_stats.csv sont calcules AVANT
alignement horaire et ne sont donc pas interpretables comme
des ecarts de prix — seuls la correlation alignee, les
volatilites et les spreads le sont. Conclusion mesuree: le
flux externe reproduit la dynamique (corr 0,58, volatilite
proche) mais pas la microstructure HFM au tick pres; la
reconstruction est donc une simulation d'execution
indicative, pas une replique HFM. C'est une limite Cas D
partielle, assumee dans tous les resultats.