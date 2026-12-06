# M2_001_DATA_AVAILABILITY_AUDIT — audit de faisabilité (inventaire, aucun signal)
Disponible dans le dépôt (audits FA-002/IC-002/MRE-001 réutilisés) :
- XAUUSD M1 bid/ask 2021–2026 non contigu (239 328 M5), spreads mesurés,
  fuseau NON confirmé ; EURUSD/USDJPY M1 même corpus (mois partiels).
- PANEL-C1 (intact, gelé) : 32 blocs D1 Dukascopy commisés (FX majeures
  complètes, indices/XAGUSD partiels) — données brutes jamais lues par
  un signal ; leur usage futur devra être déclaré (STOP_REPORT).
- CFTC COT : public gratuit hebdomadaire (hors dépôt ; collecte à
  construire, aucun achat). FRED (taux, dollar) : public gratuit.
Manquant / à identifier pour le candidat annonces :
- **Calendrier historique des publications avec horodatage exact**
  (CPI, NFP, PCE, FOMC, ISM…) : sources officielles gratuites
  (BLS, Federal Reserve, Census) pour les INSTANTS ; les valeurs
  « actual » sont archivées (FRED/ALFRED, gratuit) ; le **consensus
  (forecast) historique** est le point dur : archives commerciales ou
  reconstructions partielles — sans consensus, la « surprise » doit
  être définie autrement (voir PRIMARY_CANDIDATE, variantes honnêtes).
- Fuseau : les publications US ont des heures officielles connues ;
  l'alignement avec notre heure enregistrée non confirmée devra être
  résolu AVANT toute étude (décalage constant à établir sur les
  élargissements de spread post-publication — descriptif, autorisé).
Coûts : spreads observables barre par barre ; commissions/slippage
toujours inconnus (scénarios étiquetés, règles permanentes).
Verdict d'audit : famille annonces FAISABLE sous condition d'un audit
de calendrier en première étape de la mission suivante ; OFI non
faisable ; lead-lag faisable mais réfuté dans son sens utile ;
COT faisable (hebdo) ; divergence D1 faisable mais dupliquée.
