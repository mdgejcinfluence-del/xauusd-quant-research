# MA-061 — Verdict Cas B (principal) + Cas D (pour l'instant de declenchement)
Nos donnees reelles: des cotations Bid/Ask HFM a la
milliseconde sur deux mois, bien synchronisees avec le
statement du copieur (0,03 USD median) — la qualite et la
synchronisation ne sont pas le probleme principal (Cas C
ecarte comme cause premiere). Ce qui manque n'est pas la
precision, c'est une categorie d'information: les ticks sont
des prix affiches, pas des transactions; il n'y a ni trades,
ni profondeur, ni trace de la regle interne du flux source.
Sur ce qui est observable, le diagnostic est plus fin qu'un
simple mur: le contexte de volatilite distingue stablement
les instants proches des entrees du trader (AUC 0,77 en dev
comme en test), mais a un taux de base de 0,26% cela ne
date rien — la structure de prix, elle, ne generalise pas
(0,48 en test). Apres densification, les 85 seeds invisibles
sont les entrees les moins enfoncees et les plus isolees:
exactement celles qu'un etat de marche ne peut pas dater.
Progression credible sans nouvelles donnees: faible — on
peut encore exploiter le contexte de volatilite comme filtre
de risque (c'est le selecteur MA-059), pas comme detecteur.
Prochaine experience scientifiquement justifiee: activer la
collecte prospective scellee de decembre (MA-053) pour
disposer enfin d'un test jamais lu, et y rejouer selecteur et
couverture tels quels; l'intermarche et le calendrier macro
gratuits peuvent etre alignes en parallele pour fermer ces
questions. Aucun trading reel, aucune promesse.