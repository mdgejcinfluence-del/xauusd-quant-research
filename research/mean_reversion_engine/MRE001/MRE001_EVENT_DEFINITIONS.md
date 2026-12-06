# MRE001_EVENT_DEFINITIONS — définition primaire unique (figée)
Barres M5 bid/ask (construction FA-002/IC-002), segments continus.
À la clôture de chaque barre t éligible (13 barres antérieures dans
le segment) :
- RÉFÉRENCE REF_t = moyenne des clôtures mid des 12 barres t−12…t−1
  (ancre de prix des 60 dernières minutes, STRICTEMENT passée).
- σ_t = RV (racine de la somme des carrés) des 12 rendements mid se
  terminant en t−1, en bp (échelle 60 min, strictement passée).
- DÉVIATION DEV_t = (mid_t − REF_t)/REF_t en bp ; z_t = DEV_t / σ_t.
- ÉVÉNEMENT MRE : |z_t| ≥ 2,0 (déviation d'au moins deux fois la
  volatilité horaire récente — convention statistique figée, pas un
  optimum). Sens du fade : opposé au signe de DEV_t.
- Disponibilité : clôture de t. Mesure dès l'ouverture de t+1, prix
  exécutables dans le sens du fade.
- Réfraction : 12 barres après chaque événement (tout sens) ;
  dépendance résiduelle traitée par bootstrap par grappes de jours.
- RETOUR À LA RÉFÉRENCE (issue définie) : le mid repasse REF_t (figée
  à la détection) dans le sens du retour sous 120 min.
- INVALIDATION : le mid s'éloigne encore de REF_t d'au moins 1,0 × σ_t
  au-delà de sa position de détection (extension aggravée), sous 120 min.
Secondaire DESCRIPTIVE seulement : ancre de session (moyenne
expansive depuis 00:00 heure enregistrée, éligible après 12 barres) —
rapportée, jamais substituée à la primaire.
Témoin apparié : déviations ordinaires 0,5 ≤ |z| < 1,0, même protocole
d'appariement qu'IC-002 (session, échantillon, σ proche, sans remise,
≥24 barres de tout événement MRE).
Limites déclarées de la mesure : fenêtre de référence courte (60 min)
sensible aux prix figés (σ sous-estimé quand les rendements sont nuls
→ z gonflé sur données mortes : les événements en segment à forte
proportion de barres figées seront comptés comme contrôle de robustesse) ;
la référence roulante « suit » les tendances lentes, ce qui rend la
déviation plus rare en tendance franche mais ne l'empêche pas.
