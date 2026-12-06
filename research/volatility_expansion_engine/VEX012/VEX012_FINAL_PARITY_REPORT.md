# VEX-012 — RAPPORT FINAL DE PARITÉ (après correction age_at_check)
## Comparaison exécutée
- MQL5 : nouveau vex_vectors_output.csv (utilisateur, paquet corrigé
  du commit 19c0efe5, message MT5 « VEX parity: termine » confirmé).
- Python : VEX010_EXPECTED_PYTHON_STATES.csv (référence d'origine,
  inchangée ; ni le référentiel ni les seuils n'ont été modifiés).
## Résultats (timestamp par timestamp, 1 728 lignes)
- Timestamps alignés : 1 728 / 1 728.
- États : **1 728 / 1 728 identiques — zéro divergence.**
- Événements : 8 des deux côtés, timestamps identiques
  (2024.01.04 02:55 → 2024.01.06 00:05).
- Épisodes de détection (entrées TRANSITION) : 12 = 12 ;
  confirmations (entrées EXPANSION) : 8 = 8 ; détections non
  confirmées : 4 = 4 (mêmes épisodes).
- Transitions complètes : 123 = 123, séquences strictement identiques.
- Comptages par état identiques ligne à ligne (869 UNKNOWN,
  394 NORMAL, 287 EXPANSION_MATURE, 111 CONTRACTION, 32 EXPANSION,
  24 TRANSITION, 11 DECAY — des deux côtés).
- Les 10 divergences de VEX-011 ont TOUTES disparu, aux barres
  exactes attendues : expirations de confirmation (02:15→désormais
  alignées), maturités (03:10/07:05/00:20 alignées), épisode de
  maturité supplémentaire côté MQL5 éliminé (3 entrées des deux côtés).
## VERDICT : VEX_PARITY_VALIDATED
Le véritable code MQL5, compilé et exécuté dans MetaTrader 5,
reproduit le référentiel Python à la barre près sur l'intégralité
du vecteur de parité : mêmes calculs, mêmes états, mêmes transitions,
mêmes événements. La parité est mesurée, pas supposée.
