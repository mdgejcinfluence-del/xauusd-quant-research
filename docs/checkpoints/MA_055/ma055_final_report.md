# MA-055 — Conclusion Cas B tire vers C: le danger n'a pas de signature de regime nette sur ces donnees
La carte demandee existe (regime_label_medians.csv, 330 cycles
etiquetes sur 22 journees proxy), et sa lecon est negative mais
precise: les contextes qui precedent les cycles favorables et
les cycles dangereux ont des medianes presque identiques sur
toutes les features testees — tendance, efficacite
directionnelle, autocorrelation, volatilite, ratio cout/range.
L'intuition 'la tendance forte tue l'inventaire' n'est pas
confirmee a cet horizon (4,2% des cycles dangereux avaient une
forte efficiency prealable). Le seul filtre qui ameliore la
validation proxy (volatilite mediane: PF 2,18, hard stops
reduits de moitie) inverse son signe sur la periode de design
(PF 0,28): il depend d'une seule periode et echoue donc aux
criteres preenregistres. Il est conserve comme filtre de risque
partiel documente, pas comme filtre d'activation valide.
Reponse a la question centrale: sur les donnees disponibles,
on ne sait pas dire de facon stable quand allumer le moteur
d'inventaire — on sait seulement que le hard stop, pas le
contexte mesure ici, est ce qui borne les queues. Si un filtre
de regime existe, il lui faudra soit des features exogenes
(macro, intermarche — absentes du depot), soit les donnees
prospectives scellees de decembre 2026+ pour etre identifie
sans se raconter d'histoire sur deux mois. Aucune rentabilite
annoncee; aucun trading reel.