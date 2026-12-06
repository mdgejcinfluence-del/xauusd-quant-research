# RAPPORT FINAL DE RECHERCHE VEX (aucun EA, aucun test exécuté)
## Distinctions imposées par la mission
| Catégorie | Contenu |
|---|---|
| Faits scientifiques établis | Clustering et persistance de la volatilité (pas de la direction) ; saisonnalité intraday forte et stable (à retirer avant tout modèle) ; séparation sauts/diffusion par variation bipuissante ; compromis délai/fausses-alertes incompressible en détection de rupture |
| Hypothèses publiées | Compression -> expansion exploitable (littérature de praticiens, étude V-EXPLODE 2025 non reproduite) ; supériorité de détecteurs sophistiqués sur un seuil simple |
| Résultats reproduits (par nous) | Aucun dans cette mission (revue + architecture, comme demandé) |
| Affirmations non vérifiées | Toute rentabilité de VEX ou d'un « squeeze » sur XAUUSD/EURUSD/Nasdaq CFD après coûts |
| Méthodes proposées | Architecture A-M avec désaisonnalisation obligatoire, détection en deux couches (volatilité puis direction), taxonomie de rejet F1-F10 testable, modèle de coûts conditionnel, étude d'événements préenregistrée |
| Questions ouvertes | Profondeur/durée de compression prédictives ? Déplacement restant après détection précoce ? Coûts conditionnels pendant les expansions sur CFD ? |

## Réponses aux 15 questions finales
1. Définition défendable : une expansion est une hausse de la volatilité réalisée DÉSASONNALISÉE, persistante sur plusieurs intervalles, statistiquement extrême par rapport à sa propre distribution récente — pas « une grosse bougie ».
2. Estimateurs : RV à fréquence justifiée (signature plot, souvent 5 min) en principal, BV pour isoler les sauts, Parkinson/Garman-Klass en contrôle ; ATR seulement en secours MT5.
3. Saisonnalité : modèle multiplicatif, profil médian par intervalle estimé en walk-forward, séparé par session et par bascules DST ; validation par effondrement des autocorrélations parasites.
4. Transition : CUSUM de Page ou seuil simple à comparer honnêtement ; la littérature prévient que le simple est souvent proche du sophistiqué.
5. Compression vs faible liquidité : exiger conjointement percentile de volatilité bas ET couverture de ticks/spread normaux (couche qualité).
6. Expansion vs choc temporaire : part de sauts (RV-BV) + persistance ; un saut isolé n'est jamais un signal.
7. Direction : couche séparée, features comparées une à une, supprimée si elle n'ajoute rien hors échantillon.
8. Faux départs détectables de façon fiable (à prouver) : F1 (désaisonnalisation), F3 (prix médian), F8 (qualité), F9/F4 (classification de saut) sont les plus solides sur le papier ; F5/F6 dépendent de la couche directionnelle ; F7/F10 dépendent des distributions de l'étude.
9. Mouvement restant après détection : INCONNU — c'est LA mesure centrale de l'étude d'événements.
10. Exploitabilité après coûts : INCONNUE — les coûts conditionnels pendant les expansions décideront, comme ils ont décidé de toutes nos campagnes (morts à 3-5 bp).
11. Données : bid/ask horodatés propres par instrument, ré-inventaire du corpus avant usage ; le tick volume CFD est PARTIEL (ETUDE-VOLUME-001) et n'entre pas dans le cœur du détecteur.
12. MT5 : barres clôturées, statistiques roulantes, CUSUM — oui ; refits lourds fréquents — non sans preuve d'apport.
13. Architecture minimale défendable : couches A-F + H-J + journal K (le reste s'ajoute sur preuve).
14. Avant l'EA : l'étude d'événements préenregistrée, complète, avec verdict binaire.
15. Évidence suffisante pour la phase expérimentale suivante ? **Oui pour l'ÉTUDE D'ÉVÉNEMENTS** (question scientifique propre, design prêt, coûts intégrés) ; **non pour tout ce qui ressemble à une stratégie ou un robot**.

## Avertissement d'antériorité (à ne pas perdre)
La famille contraction->expansion a déjà été rejetée chez META
ALPHA dans des stratégies complètes. Si l'étude d'événements
montre que le phénomène net est le même que celui déjà mesuré,
VEX sera classée DUPLICATE et fermée — pas renommée une fois de plus.
