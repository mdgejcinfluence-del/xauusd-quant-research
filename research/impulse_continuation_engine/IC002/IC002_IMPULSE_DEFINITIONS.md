# IC002_IMPULSE_DEFINITIONS — définition primaire figée (détail normatif : préenregistrement)
PRIMAIRE (unique) : impulsion = fenêtre W = 6 barres M5 (30 min) se
terminant en t, telle que :
- Déplacement D = rendement log clôture_{t} vs clôture_{t−6}, en bp, signé.
- Volatilité de référence σ : RV (racine de la somme des carrés) des
  12 rendements M5 se terminant en t−6 (60 minutes STRICTEMENT avant
  la fenêtre d'impulsion), convertie en volatilité attendue sur 30 min
  par σ_W = σ × sqrt(6/12). Aucune donnée de la fenêtre ni du futur.
- Score = D / σ_W. Efficacité ER = |Σ rendements de la fenêtre| /
  Σ|rendements de la fenêtre| (Kaufman ; 1 = rectiligne).
- IMPULSION QUALIFIÉE : |score| ≥ 2,0 (déplacement de 2 écarts-types
  attendus — convention statistique figée, pas un optimum historique)
  ET ER ≥ 0,5 (le déplacement net représente au moins la moitié du
  trajet — majorité définitoire, pas un optimum).
- Direction = signe(D). Détection disponible à la CLÔTURE de la barre t.
  Jamais détectée sur sa continuation : la fenêtre s'arrête en t.
- Réfraction : 12 barres après une détection (toute direction), pour
  limiter le chevauchement ; la dépendance restante est traitée par
  bootstrap par grappes de jours (préenregistrement §stats).
Mesures secondaires DESCRIPTIVES (jamais substituts) : persistance
(part de barres de même signe dans la fenêtre, profondeur du pire
retracement intra-fenêtre) ; momentum de séance (rendement depuis
00:00 heure enregistrée, descriptif calendaire) ; étiquette maturité
|score| ≥ 3 (descriptive seulement).
Mouvement ordinaire (témoin construit) : même calcul, 0,5 ≤ |score| < 1,5
ET ER ≥ 0,5 — seul le niveau de déplacement diffère.
Invalidation (mesurée) : clôture repassant le prix d'origine
clôture_{t−6} contre la direction, dans les 24 barres post-détection.
Consolidation (mesurée) : ni invalidation, ni |mouvement brut 120 min|
> σ_W. Continuation (mesurée) : mouvement net signé > 0 à l'horizon.
