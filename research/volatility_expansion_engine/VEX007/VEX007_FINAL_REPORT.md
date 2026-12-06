# RAPPORT FINAL VEX-007 — validation comportementale avant portage
Réponses aux trois audits : (A) UNKNOWN 38 % expliqués — ~18 %
score indisponible (profil 60 j sur corpus discontinu), ~82 %
qualité/incertitude sur barres figées/absentes de la source ;
comportement protecteur conforme, à re-mesurer sur flux continu
pendant la phase de parité. (B) Persistance : 3 manques trouvés,
3 corrections appliquées avec tests (constante codée en dur
supprimée, critère de maturité de la spec implémenté, diagnostics
enrichis). (C) Réconciliation exacte : 1 049 détections =
1 032 événements + 12 faux départs + 5 interruptions UNKNOWN.
Replay mensuel (juillet 2023, choisi par règle) : 18 détections,
18 événements, 0 faux départ, durées jusqu'à ~6 h, exemples
journalisés au rapport. Robustesse : 25/25 tests (dont anti-fuite
et déterminisme conservés après corrections).
**VERDICT : READY_FOR_MQL5_PORT_WITH_LIMITATIONS** — le portage
peut commencer ; devront être conservés et testés pendant la
parité : le taux d'UNKNOWN sur flux réel continu (à re-mesurer),
les paramètres TO_CALIBRATE (dont efficiency_reflux_ratio),
le percentile d'amplitude (référence ≥ 5 épisodes), et la
référence de non-régression chiffrée (1 049/1 032 sur ce corpus).
Aucun trading, aucun EA, aucun Gemini dans cette mission.
La phase suivante (portage MQL5) ne commence pas ici.
