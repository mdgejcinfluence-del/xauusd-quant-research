# IC003_S_ANTI_RESTART_FILTER — filtre anti-redémarrage (gelé, enseignements META-001 / IC-002-R1)
Une impulsion candidate est EXCLUE de l'échantillon admissible (et comptée) si l'une des conditions suivantes est remplie, toutes mesurables à la détection :
R1 Gel immédiat : ≥10 minutes M1 figées consécutives immédiatement avant le début de la fenêtre d'impulsion (redémarrage, 7,2 % des impulsions IC-002).
R2 Référence contaminée : >20 % de minutes M1 figées dans la fenêtre de référence σ (les 60 min précédant la fenêtre d'impulsion).
R3 Fenêtre contaminée : >20 % de minutes M1 figées dans la fenêtre d'impulsion (30 min).
R4 Segment/journée : détection hors segment continu, ou journée absente dans la fenêtre de mesure requise (classe DONNÉES_INSUFFISANTES).
Le seuil de 20 % est une convention d'audit déclarée (IC-002-R1 mesurait >30 % ; 20 % est plus strict et figé avant calcul — il ne provient d'aucune optimisation de performance). Les événements filtrés sont documentés, jamais présentés comme un historique continu.
