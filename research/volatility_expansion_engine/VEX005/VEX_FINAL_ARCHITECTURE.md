# ARCHITECTURE FINALE VEX (conception technique définitive)
## Vue d'ensemble
VEX est une bibliothèque quantitative déterministe qui transforme
un flux de barres bid/ask clôturées en ÉVÉNEMENTS d'expansion de
volatilité journalisés. VEX ne passe aucun ordre, ne connaît aucun
compte, et fonctionne intégralement sans IA (Gemini = interface
événementielle future OPTIONNELLE, hors chemin critique, section 8
de la mission : aucune implémentation dans cette mission).
## Séparation en couches (comparaison technique en section 7)
- Bibliothèque quantitative (cœur) : modules 3-10, 12 — fonctions
  pures sur des fenêtres de données, aucune E/S, aucun horloge
  système : mêmes entrées + même configuration ⇒ mêmes sorties.
- Service de données : module 1-2 (adaptateurs broker/fichier),
  seul responsable des horodatages et des trous.
- Machine à états : module 9, consomme les scores, publie l'état.
- Interface MT5 : adaptateur mince (MQL5) qui alimente le service
  de données et consomme les événements ; le cœur ne dépend pas de MT5.
- Journalisation : module 14, écriture append-only (JSON Lines).
- Configuration : fichier versionné, hashé dans chaque événement.
Choix de langage du cœur (comparaison) : Python (référence,
tests, relecture historique — écosystème du projet : Polars/
DuckDB) ET portage des seules statistiques récursives en MQL5
pour le temps réel MT5. Les deux implémentations doivent passer
les MÊMES vecteurs de test (VEX_TEST_STRATEGY) : c'est la condition
de parité, pas une préférence. Alternative écartée : DLL externe
depuis MQL5 (déploiement broker, sécurité, débogage) — révisable
si la parité MQL5 échoue sur les percentiles.
## Flux (aucun contournement)
Data Input → Data Quality → Volatility Measurement → Seasonal
Adjustment → Regime Detection → Jump Classification → Expansion
Qualification → Persistence Assessment → State Machine →
Execution Conditions → Signal Output → Diagnostics/Logging.
Uncertainty Management observe 2→11 et peut forcer UNKNOWN.
Directional Analysis : module 10 OPTIONNEL, désactivé par défaut
(cfg.direction.enabled=false) ; son absence ne bloque rien.
## Matrice de dépendances (extrait ; complète dans VEX_MODULE_CONTRACTS)
Quality dépend de Input ; Measurement de Quality ; Seasonal de
Measurement ; Regime de Seasonal ; Jump de Measurement ;
Qualification de Regime+Jump ; Persistence de Qualification ;
State Machine de Qualification+Persistence+Uncertainty ;
Execution de State Machine+Input(spread) ; Output de tout ;
Logging de tout (lecture seule). Aucune dépendance inverse.
## Contraintes temps réel
Calcul par barre clôturée M5 (configuration de référence de
l'étude) : O(fenêtre) borné, tampons circulaires dimensionnés par
la configuration ; budget cible < 5 ms/barre sur poste standard ;
aucune allocation dynamique dans la boucle MT5.
