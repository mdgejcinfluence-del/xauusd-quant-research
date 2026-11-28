# Reproductibilite
Collecte: ci_tools/ma018_collect.py (mecanisme edge02_dukascopy, flux
public Dukascopy) via .github/workflows/ere_ma018.yml. Verification:
ci_tools/ma018_verify_align.py. Protocole: trader003_discrimination.py
avec arguments (glob octobre, sortie 018, decalage 3). Balance:
extraction du releve original (sections balance, references exclues)
-> BALANCE_HISTORY.csv. Registres: EXTENDED_ENTRY_REGISTER.csv,
EXTENDED_NON_ENTRY_REGISTER.csv, TICKET_ALIGNMENT_REGISTER.csv.