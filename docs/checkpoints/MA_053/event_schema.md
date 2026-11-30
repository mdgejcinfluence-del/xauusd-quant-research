# Composant A — Schema d'evenement standard
Champs obligatoires (ci_tools/ma053_event_schema.py, validation
stricte): event_id (EVT-<famille>-<ts ms>-<SIDE>), family,
family_version, side_candidate, symbol, ts_event, entry_bid,
entry_ask, entry_mid, spread, source_dataset, source_partition,
primary_params_json, primary_params_hash (SHA-256 tronque du JSON
trie — toute divergence est rejetee), generator_name,
generator_version, git_commit, created_at. Un evenement est une
occasion detectee, jamais une transaction passee.