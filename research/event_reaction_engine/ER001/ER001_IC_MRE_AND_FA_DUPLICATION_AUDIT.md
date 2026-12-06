# ER001_IC_MRE_AND_FA_DUPLICATION_AUDIT — duplication : le test avant le nom
- vs IC-002 : si l'événement ER = « impulsion détectée après une
  annonce » sans variable de surprise ni fenêtre de digestion, c'est
  IC-002 restreint aux minutes d'annonce — duplication totale. Le
  critère de non-duplication constructible : trajectoires
  post-digestion des événements d'annonce comparées aux impulsions
  ordinaires APPARIÉES (session, volatilité, amplitude) ; si les
  distributions coïncident, la famille n'existe pas.
- vs MRE-001 : fader le spike d'annonce parce qu'il « va trop loin »
  est la déviation MRE avec un prétexte calendaire ; la différence
  exigible : le fade devrait être conditionné par la surprise
  (sur-réaction = prix au-delà de ce que la surprise justifie), ce
  qui exige le consensus — sans lui, duplication probable.
- vs FA (famille fermée) : un spike qui balaye le plus haut de la
  veille puis revient est un événement FA-A déjà mesuré ; l'étiquette
  « c'était une annonce » ne le ressuscite pas. Les événements ER
  chevauchant des niveaux FA devront être rapportés, pas exploités
  comme nouveauté.
- vs VEX : voir VEX_COMPLEMENTARITY — l'étiquette ne suffit pas.
Conclusion : la seule version non dupliquée par construction est
celle où la sélection et la prédiction portent sur l'information
exogène (type d'annonce, surprise ou son substitut déclaré, phase
de digestion), avec le contrôle apparié « impulsions ordinaires »
préenregistré comme juge.
