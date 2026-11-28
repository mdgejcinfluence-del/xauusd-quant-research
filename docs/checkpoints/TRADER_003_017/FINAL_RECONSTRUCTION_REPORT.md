# RAPPORT FINAL MA-017 — Ce que nous savons de TRADER_003
DECOUVERT (preuves): EA MT4 de retour a la moyenne; fuseau serveur
UTC+2 prouve par les prix; activation evaluee sur clotures M1 dans la
fenetre 04h-19h; panier unique; renforcement a pas fixe 7,8bp sans
martingale; liquidation groupee a +3,7bp du prix moyen; lot
proportionnel au capital avec bascule le 2026-11-02; aucun stop
observe; attente conditionnelle sans timer.
RECONSTRUIT (fonctionnement): surveillance -> repli contraire de
10-30min -> retournement court amorce -> panier -> grille -> objectif.
IDENTIFIE AVEC PRECISION: geometrie, liquidation, dimensionnement,
horloge, fenetre, etats (confiance ELEVEE, mesures directes).
HYPOTHESES ETAYEES: composantes de l activation (repli + retournement,
confiance MOYENNE); etat interne non observable comme explication de
la selectivite residuelle.
IMPOSSIBLE A DEDUIRE des traces actuelles: la variable complementaire
exacte de l activation (17-18 episodes alignes, une seule fenetre);
la nature de la bascule de lot; la queue reelle (positions ouvertes);
la marge. LES DONNEES ACTUELLES NE SUFFISENT PAS a identifier la regle
complete: il faut une seconde fenetre tick alignee sur d autres
episodes du meme bot, ses positions ouvertes et ses lignes de
balance. NIVEAUX: reconstruction comportementale ELEVEE; mecanisme
d activation MOYEN; avantage economique NON VALIDE (Moteur I).