# Pseudo-code final (partie validee / approximative / inconnue)
Pour chaque flux T independant:
1. Surveiller XAUUSDc.                                  [valide]
2. Si aucun panier actif du meme sens:
     detecter un contexte de sur-extension;             [approximatif: seuils MA-045]
     attendre un retournement court terme engage;       [composante etablie: 81,9-85,6% des entrees]
     si le filtre de selectivite passe: ouvrir.         [INCONNU: filtre exact non identifiable en M1]
3. Panier BUY actif: si le prix baisse d'environ 3 USD depuis la derniere entree et delai >= ~5 min: ajouter BUY, lot comparable.   [valide: grille et delai MA-043]
4. Panier SELL actif: symetrique a la hausse.            [valide]
5. Calculer le prix moyen pondere du panier.            [valide]
6. Fermer le panier BUY si le prix repasse au-dessus du prix moyen avec l'edge dependant de la profondeur (1,7/1,5/0,35 USD deduits).   [valide: structure; valeurs deduites]
7. Fermer le panier SELL symetriquement.                [valide]
8. Paniers profonds: objectif reduit, proche du break-even positif (0,35 USD deduit).   [valide: structure observee]
Le filtre exact de selectivite initiale n'est pas connu: c'est la
seule piece manquante, et elle n'est pas identifiable avec des
bougies M1 OHLC sans bid/ask.