# PARITÉ PYTHON/MQL5 — état honnête des preuves
Ce qui est PROUVÉ à ce jour :
1. Le code MQL5 réel compile (0 erreur, MetaEditor de l'utilisateur).
2. Le code MQL5 réel a exécuté le moteur sur l'historique du broker
   de l'utilisateur et produit des événements au format attendu,
   avec des scores et incertitudes plausibles (captures Experts).
3. Les vecteurs communs (7 scénarios, états barre par barre) sont
   auto-vérifiés côté Python ; le script MQL5 de parité et le CSV
   compagnon existent pour produire la comparaison ligne à ligne.
Ce qui n'est PAS prouvé : la comparaison chronologique ligne à
ligne Python contre MQL5 sur les mêmes barres. L'environnement de
développement ne peut pas exécuter MQL5 (pas de MT5/MetaEditor),
et présenter le replay Python ci-joint comme une preuve de parité
du binaire serait exactement la confusion interdite par la mission.
Mécanisme vérifiable proposé pour clore ce point sans long test
sur le PC de l'utilisateur : un test COURT — exécuter
VexParityTest.mq5 (quelques secondes, fichier de 1 728 barres du
scénario d'expansion) lors d'un prochain passage sur MT5, puis me
transmettre vex_vectors_output.csv ; la comparaison à la première
divergence se fait ici. En attendant, la référence chiffrée du
replay Python (1 049/1 032/12/5) reste la référence à réconcilier
côté MQL5, pas un résultat MQL5.
Différences connues déjà documentées (VEX-008) : format
d'event_id, bid/ask reconstruits par le spread dans MT5,
u4 reproduit à l'identique (bizarrerie assumée des deux côtés).
