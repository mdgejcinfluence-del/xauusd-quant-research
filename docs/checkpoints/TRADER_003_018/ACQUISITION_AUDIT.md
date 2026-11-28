# Audit d acquisition
Sources passees en revue: depot GitHub (ticks Dukascopy deja collectes
20-27 nov 2026; corpus Kaggle/Drive certifie jusqu au 2026-09-30 sans
les jours du bot), releve MT4 original conserve localement (sections
comptables et positions), workflows CI existants. Acquisition realisee:
collecte Dukascopy publique (meme mecanisme que MA-EDGE-02, sans
compte ni cle) des ticks 5-8 octobre 2026 via le workflow ere_ma018,
verifiee par appariement de prix. Positions ouvertes: section absente
du releve (verifie dans le fichier original) — indisponibles, pas
recuperables par un moyen autorise connu. Lignes de balance: presentes
dans le releve original, extraites (BALANCE_HISTORY.csv).