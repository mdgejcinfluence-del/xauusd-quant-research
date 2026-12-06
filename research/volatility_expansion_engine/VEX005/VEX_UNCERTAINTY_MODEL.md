# MODÈLE D'INCERTITUDE
U_t ∈ [0,1] agrège quatre composantes mesurables :
u1 qualité (part de barres non-OK dans la fenêtre) ;
u2 désaccord de mesure |RV − Parkinson| / RV borné ;
u3 complétude (observations du profil et du percentile vs requis) ;
u4 vol-of-vol locale (écart-type de ln S sur la fenêtre, normalisé
par sa propre distribution passée).
U = max pondéré (formule exacte et pondérations : paramètres de
conception à calibrer sur vecteurs synthétiques où la vérité est
connue — ex. profil tronqué ⇒ u3 doit monter — jamais calibrés
pour « améliorer » un résultat de marché).
Effets : U > cfg.uncertainty_max ⇒ UNKNOWN ; U intermédiaire ⇒
état publié avec son U (le consommateur décide, VEX informe).
Chaque état a ainsi un niveau d'incertitude documenté et
journalisé. UNKNOWN n'est pas une erreur : c'est la réponse
correcte à une information insuffisante (D4).
