# ER001_FINAL_REPORT — Event Reaction Engine, recherche scientifique approfondie
Mission documentaire uniquement : aucun backtest, aucun test de
multiplicité consommé (compteur inchangé à 134), aucun
préenregistrement créé, aucun code, missions antérieures intactes.
## Ce que la recherche établit
- L'incorporation des surprises macro dans les prix des marchés de
  référence est RAPIDE (ajustement principal ~1 minute sur les
  Treasuries, Balduzzi et al. 2001 ; sauts conditionnels en temps
  réel, Andersen et al. 2007). L'or y réagit spécifiquement par le
  canal des taux réels (IMF WP/09/140). Il faut donc abandonner
  l'image naïve « trader la nouvelle » : à l'échelle M5 d'un CFD,
  le spike est la phase la moins exécutable (spreads maximaux,
  normalisation en 5–15 minutes).
- Ce qui peut rester, et qui n'a jamais été mesuré chez nous : la
  phase POST-digestion conditionnée par l'information exogène
  (type d'annonce, surprise ou substitut déclaré), comparée aux
  impulsions ordinaires appariées — le seul montage où Event
  Reaction n'est ni IC-002 avec un calendrier décoratif, ni un fade
  de spike (MRE), ni un niveau balayé un jour d'annonce (FA fermée),
  ni une étiquette sur VEX.
- Les points durs sont nommés et testables AVANT tout calcul de
  performance : calendrier historique officiel (gratuit, à
  construire), alignement du fuseau sur les instants ET (résoluble
  descriptivement par les élargissements de spread), consensus
  historique (peut-être indisponible gratuitement — trois options
  honnêtes écrites, dont le renoncement déclaré), puissance
  statistique bornée par le nombre d'annonces.
- L'audit des originaux (M2-001 relu dans le fichier, rapports
  FA/IC/MRE/FA-004, registre) confirme la nouveauté du mécanisme et
  écrit le test de duplication à l'avance : si les trajectoires
  post-digestion des annonces coïncident avec celles des impulsions
  ordinaires appariées, la famille n'existe pas.
## Candidats
Principal : réaction post-digestion aux annonces programmées,
conditionnée par l'information publiée (PRIMARY_CANDIDATE).
Alternatives : filtre de non-réaction (information d'état et
d'abstention) ; transmission différée taux/dollar → or pendant la
digestion (données de taux intraday à construire). Écartés : fade
du spike (duplication présomptive), dérive multi-jours (preuve
faible), volatilité événementielle (étiquette de VEX).
## VERDICT : READY_FOR_CANDIDATE_PRE_REGISTRATION
Au sens strict : une mission distincte ER-002 (définition +
préenregistrement) est justifiée, à condition que sa première étape
soit l'audit descriptif calendrier/consensus/fuseau et le calcul de
puissance — avant tout calcul de performance. Ce verdict ne dit ni
rentabilité, ni conception validée, ni moteur.
Aucune mission ER-002 n'est commencée. Décision au fondateur.
