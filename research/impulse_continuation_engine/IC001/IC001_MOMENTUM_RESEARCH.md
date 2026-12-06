# IC001_MOMENTUM_RESEARCH — familles de momentum et place d'IC
| Famille | Horizon | Preuve | Statut META ALPHA |
|---|---|---|---|
| Time-Series Momentum | 1–12 mois | A (58 futures) | PANEL-C1 préenregistré NON lancé (TSMOM252) — ne pas dupliquer |
| Cross-Section Momentum | mois | A (actions) | Hors périmètre (un seul instrument) |
| Momentum intraday de séance | première→dernière ½ h | A puis réplication éteinte | Candidate IC-C (structure de séance, pas impulsion libre) |
| Post-Impulse Drift | minutes–heures | Mixte, souvent retournement | Cœur d'IC : IC-A/IC-B, à mesurer |
| Momentum de volatilité | heures–jours | Amplitude oui, signe non | C'est VEX — pas IC |
| Momentum post-annonce | minutes–heures | B/C, phases documentées | Sous-cas d'IC-A étiqueté annonce, jamais confondu |
## Distinctions qui changent la conception
- Le momentum mensuel vit de la sous-réaction lente ; l'impulsion
  intraday vit (si elle vit) de l'absorption incomplète d'un choc.
  Mélanger les horizons dans une définition serait une faute de conception.
- La continuation de séance (Gao) est CALENDAIRE : elle n'exige aucune
  « grosse bougie ». La continuation post-impulsion (IC) est
  ÉVÉNEMENTIELLE : elle exige un déplacement qualifié. Deux moteurs
  potentiels différents ; IC-002 ne doit tester qu'une famille primaire.
- Momentum crash : les continuations s'inversent violemment quand le
  choc était de liquidité (paniques, annonces surprises contraires).
  La gestion de maturité (DEFINITIONS §5) est le rempart conceptuel.
## Verdict de famille pour IC
La famille défendable pour un moteur intraday XAUUSD est le
post-impulse drift ÉVÉNEMENTIEL sous conditions d'efficacité, avec le
momentum de séance comme candidate secondaire structurée. Tout le
reste est soit déjà alloué (PANEL-C1), soit VEX, soit hors données.
