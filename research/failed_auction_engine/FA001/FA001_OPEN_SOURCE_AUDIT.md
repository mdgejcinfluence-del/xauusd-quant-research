# AUDIT OPEN SOURCE (GitHub exploré ce jour, lecture seule)
- bfolkens/py-market-profile (413 étoiles, licence NOASSERTION) :
  déjà audité (EXT-018, outil de calcul TPO/volume, pas une
  stratégie) — réutilisable conceptuellement pour le TPO.
- cenobar/TPO (23 étoiles, pas de licence affichée) : calcul de
  profil ; licence absente = prudence d'usage.
- pedrobraiti/volume-profile-trading (4 étoiles, MIT) et petits
  dépôts Volume Profile (0-4 étoiles) : implémentations de calcul,
  aucune validation temporelle.
- pawon002/Real-Time-Market-Structure-Liquidity-Event-Detection
  (1 étoile) : détection d'événements de structure/liquidité,
  pas de preuve publiée.
- L'archétype « sweep and recovery » est discuté publiquement
  (Trading-Strategy-Analyser, issue 355) avec les bonnes questions :
  niveau évident comme règle fixe, invalidation nette, et le
  constat que la confirmation order-flow « n'est pas codable sans
  données de profondeur » — exactement notre limite CFD.
Aucun détecteur de Failed Auction open source examiné ne fournit :
définitions causales testées, coûts, ou validation hors échantillon.
Risque look-ahead typique de ces codes : niveaux calculés sur la
session COMPLÈTE puis appliqués rétrospectivement à l'intérieur
de la session (le POC du jour utilisé à 10h est une fuite classique).
