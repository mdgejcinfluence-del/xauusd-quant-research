# Composant E — Registre d'essais renforce
ci_tools/ma053_experiment_registry.py: JSONL append-only
(docs/checkpoints/MA_053/experiment_registry.jsonl), trial_id
sequentuel, hash SHA-256 de la configuration (teste: deux
configurations differentes donnent deux hashs, et le hash est
reproductible), hash de fichiers pour les manifestes de donnees.
Il repond aux questions du controle de snooping: combien de
variantes (compter), quels parametres (config_hash), quelles
periodes (champs train/validation/test a renseigner par essai),
quels resultats negatifs (result_status, jamais supprimes).
Il complete le registre chaine du depot (646+ entrees) sans le
remplacer: le ledger reste la preuve d'existence horodatee,
ce registre-ci est l'index machine-readable des essais MA-053+.