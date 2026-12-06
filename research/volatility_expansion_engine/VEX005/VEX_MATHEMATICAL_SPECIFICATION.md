# SPÉCIFICATION MATHÉMATIQUE VEX (formules opposables)
Notations : barres M5 indexées t (clôturées) ; mid_t = (bid+ask)/2
à la clôture de la barre ; r_t = ln(mid_t / mid_{t-1}).
Toute fenêtre ne traverse jamais un trou de données > cfg.max_gap
(le calcul redémarre après un trou : voir VEX_ERROR_HANDLING).
## 1. Volatilité réalisée (fenêtre W = cfg.rv_window_bars, 12 dans l'étude)
RV_t = sqrt( Σ_{i=0..W-1} r²_{t-i} ) × 10⁴  [bp sur la fenêtre]
## 2. Variation bipuissante et sauts
BV_t = sqrt( (π/2) · (W/(W-1)) · Σ |r_{t-i}|·|r_{t-i-1}| ) × 10⁴
Part de sauts : J_t = max(0, RV² − BV²) / RV² ∈ [0,1].
Classe : JUMP_DOMINANT si J_t > cfg.jump_share_max (0,5 dans
l'étude) ; GRADUAL sinon ; UNKNOWN_JUMP si fenêtre incomplète.
La classification est statistique : elle ne nomme aucune annonce.
## 3. Désaisonnalisation (walk-forward, anti-fuite)
Créneau s(t) = heure×12 + minute/5 (288 créneaux, horloge
configurée cfg.clock — fuseau à confirmer, limitation L2).
Profil P_t = médiane { RV_u : s(u)=s(t), u dans les cfg.profile_days
(60) jours précédents, jour courant EXCLU } ; valide si au moins
cfg.profile_min_obs (10) observations, sinon score indisponible.
Score désaisonnalisé : S_t = RV_t / P_t  (sans dimension).
Formulation écartée : profil moyen (sensible aux extrêmes) et
régression harmonique (sur-lissage des pics) — cf. VEX-002.
## 4. Percentiles conditionnels
Q_t = rang de S_t dans { S_u : u dans les cfg.percentile_days
(20) jours précédents } ∈ [0,1] ; indisponible si < cfg.pct_min_obs.
## 5. Détection — seuil simple (principal, D8 tranchée par VEX-004)
Alarme TRANSITION au premier t tel que S_t ≥ cfg.score_on (2,0
dans l'étude) après un état < cfg.score_on, hors période de
réfraction cfg.refractory_bars (12) suivant la dernière alarme.
CUSUM (référence comparative uniquement, ne déclenche rien) :
C_t = max(0, C_{t-1} + ln S_t − cfg.cusum_k) ; tracé au journal
si C_t > cfg.cusum_h. Justification du rejet comme principal :
étude VEX-004 (4 008 alarmes contre 1 302, fausses alertes
massives au sens du protocole figé, sans gain démontré).
## 6. Qualification
Intensité I_t = S_t (et son percentile Q_t). Persistance :
âge a = barres depuis l'entrée en EXPANSION ; amplitude déjà
réalisée A = (max−min depuis l'entrée)/prix en bp, exprimée en
percentile des amplitudes historiques d'expansions (relatif,
jamais de bp absolus — instabilité mesurée 25→52 bp).
Maturité : MATURE si le percentile d'amplitude ≥ cfg.maturity_pct
ou si l'efficacité (déplacement |clôture| / amplitude) retombe
sous son percentile cfg.efficiency_pct.
## 7. Incertitude (détail VEX_UNCERTAINTY_MODEL)
U_t = combinaison bornée [0,1] de : qualité des données, désaccord
|RV−estimateur de contrôle|/RV, complétude du profil, vol-of-vol
(écart-type de ln S sur la fenêtre). Au-delà de cfg.uncertainty_max
→ état UNKNOWN. Les pondérations initiales sont des paramètres de
CONCEPTION à calibrer sur les vecteurs de test, pas des constantes
découvertes : leur procédure de calibration est spécifiée, leurs
valeurs devront être journalisées dans la configuration.
## 8. Paramètres : statut honnête
Les valeurs « dans l'étude » (W=12, profil 60 j/10 obs, percentile
20 j, score_on=2,0, réfraction 12, sauts 0,5) sont les valeurs
FIGÉES du protocole VEX-004 : ce sont les défauts de configuration
v1 parce qu'elles ont produit les résultats documentés, NON parce
qu'elles seraient optimales. Toute autre valeur exige une étude
préenregistrée (compteur de tests). Voir VEX_CONFIGURATION_SPECIFICATION.
