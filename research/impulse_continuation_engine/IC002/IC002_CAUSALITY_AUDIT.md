# IC002_CAUSALITY_AUDIT — audit de causalité (procédure préenregistrée)
- Chaîne temporelle : début du mouvement (t−6) → fenêtre 30 min →
  détection à la CLÔTURE de t → mesure dès l'ouverture de t+1. La
  volatilité σ n'utilise que les 12 rendements se terminant en t−6
  (strictement avant la fenêtre) — assertion vérifiée par événement.
- Troncation : **200/200** détections reproduites à
  l'identique (score et ER au 1e-9) sur données tronquées à la détection.
- Replay intégral : hash du fichier d'événements identique entre deux
  exécutions complètes (`738d115d…`). Déterminisme confirmé.
- Fenêtres glissantes : un seul script, revu ; aucun niveau, aucune
  statistique n'utilise de barre postérieure à son instant d'usage.
- Données manquantes : scores inéligibles en début de segment ou si
  Σ|rendements| = 0 (barres figées) — exclus et comptés (239 328 barres,
  fenêtre éligible là où 18 barres antérieures continues existent).
- Une impulsion n'est jamais détectée sur sa continuation : la fenêtre
  de détection se termine à la barre de détection, la mesure commence
  à la barre suivante. Conclusion : **causalité conforme au protocole**.
