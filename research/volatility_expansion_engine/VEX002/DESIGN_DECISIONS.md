# DÉCISIONS PROPOSÉES (justifiées) vs DIFFÉRÉES
Déjà décidées (avec justification) :
- D1. Désaisonnalisation AVANT toute détection (fait établi :
  sinon on détecte l'horloge). Décidé.
- D2. Mesure principale = RV + BV (sépare les sauts), ATR relégué
  au secours MT5 (mélange tout, unités de prix). Décidé.
- D3. Détection et direction en couches séparées, direction
  supprimable sans perte si elle n'ajoute rien (persistance ne
  donne pas le signe). Décidé.
- D4. NO TRADE/UNKNOWN comme sorties normales (le refus est un
  résultat, pas un bug). Décidé.
- D5. Étude d'événements avant tout robot ; verdict binaire
  préenregistré (héritage des campagnes du projet). Décidé.
- D6. Coûts conditionnels par état intégrés dès l'étude
  (toutes nos campagnes sont mortes entre 2 et 5 bp). Décidé.
Différées (recherche/étude requise) :
- D7. Estimateur exact et fréquence (signature plot dans l'étude).
- D8. Détecteur de transition (CUSUM vs seuil simple : à battre en données).
- D9. Seuils numériques des états (préenregistrement, pas ici).
- D10. Toute couche directionnelle : features retenues seulement
  sur valeur ajoutée hors échantillon démontrée.
- D11. Rôle éventuel du volume : exclu du cœur (PARTIEL), révisable
  seulement avec des données de trades réels.
