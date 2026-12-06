# IC001_MATHEMATICAL_DEFINITIONS — définitions candidates (aucune choisie, aucun seuil)
Cadre commun : barres M5 bid/ask ; tout indice t n'utilise que des
barres ≤ t ; la détection est disponible à la clôture de la barre de
détection ; le mouvement restant se mesure APRÈS, en prix exécutables.
## IC-A — Déplacement normalisé avec efficacité (primaire candidate)
Sur une fenêtre W de barres se terminant en t : déplacement signé
D = (clôture_t − clôture_{t−W})/clôture en bp ; volatilité de référence
σ = RV des rendements M5 sur une fenêtre passée figée (désaisonnalisée
ou non — choix à préenregistrer) ; score = D/σ. Efficacité (Kaufman) :
ER = |D| / Σ|rendements| sur W (1 = trajet rectiligne, ~0 = chop).
Impulsion candidate : |score| élevé ET ER élevé (à quantifier par le
préenregistrement, jamais par le résultat). Continuation mesurée dans
le signe de D. Invalidation : retour au prix d'origine de la fenêtre.
Données : prix seuls. Risque : W et les seuils = degrés de liberté à
figer ; la normalisation σ passée doit être strictement walk-forward.
## IC-B — Persistance des rendements (candidate)
Séquence de rendements M5 de même signe avec faible retracement
maximal intra-trajet ; score = rendement cumulé signé pondéré par la
régularité (part de barres de même signe, profondeur du pire pullback
relatif au trajet). Distingue la progression « en escalier » du spike
unique. Risque : très corrélée à IC-A — IC-002 devra n'en garder
qu'une comme primaire pour ne pas doubler les chances.
## IC-C — Momentum de séance structuré (secondaire candidate)
Transposition Gao/Baltussen : rendement depuis l'ouverture d'un
créneau défini (heure enregistrée) jusqu'à un point figé, mouvement
subséquent mesuré dans le même sens jusqu'à la fin du créneau.
Causalité triviale ; mais dépend entièrement du fuseau non confirmé
et d'une structure de séance CFD qui n'a ni ouverture ni clôture
d'échange réelles. Défendable seulement comme descriptive secondaire.
## Séparation des étapes (imposée à toute définition retenue)
1 Détection de l'impulsion → 2 Qualification (efficacité, contexte de
volatilité VEX) → 3 Maturité (âge, extension rapportée à σ, part du
mouvement médian déjà consommée) → 4 Confirmation éventuelle de
continuation (nouvelle progression ou pullback tenu — au choix figé)
→ 5 Mesure du reste → 6 Invalidation (perte de l'origine/pullback).
Confondre 1 et 4 (détecter sur la continuation elle-même) est la fuite
classique de cette famille : interdite par construction.
Aucune définition n'est recommandée ici : IC-A vs IC-B se départagent
par l'étude préenregistrée (une primaire, une secondaire au maximum),
pas au goût, et surtout pas au résultat.
