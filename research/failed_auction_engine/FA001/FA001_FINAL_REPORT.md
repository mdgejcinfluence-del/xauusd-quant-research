# RAPPORT FINAL FA-001 — recherche du Failed Auction Engine
Synthèse : le phénomène (franchissement sans acceptation puis
réintégration) repose sur un mécanisme micro-fondé (clusters de
stops, Osler 2003) et une théorie de praticiens structurée (AMT :
valeur, POC-TPO, excess, poor highs ; Failed Auction de Barros
sur Initial Balance). Quatre définitions causales candidates sont
formulées (FA-A sweep simple, FA-B Barros/IB, FA-C acceptation
échouée, FA-D contexte de valeur) sans qu'aucune soit choisie.
Les preuves publiques disent quelque chose de précis et de
sobre : le sweep prédit mieux la rotation/l'amplitude que le
signe (comptage NQ), l'espérance nette après coûts n'est
démontrée nulle part proprement, et un signal fragile suggère
que l'or accepterait mieux ses breakouts que le FX — à regarder
en face. Nos données bid/ask suffisent aux définitions par
prix/temps ; le volume réel par niveau reste inaccessible
(PARTIEL), ce qui déclasse le POC volume en POC-TPO déclaré.
Architecture cible : 15 responsabilités, module de niveaux
EX ANTE comme garde anti-fuite centrale, aucune dépendance à VEX.
**VERDICT : READY_FOR_TARGETED_EVENT_STUDY** — la prochaine étape
n'est pas encore la conception technique : c'est une étude
d'événements préenregistrée (une définition primaire, une
secondaire au maximum ; niveaux, délai et métriques figés avant
calcul ; compteur de tests consommé) qui doit mesurer fréquence,
délai, excursion, mouvement restant après confirmation et part
des annonces, par session. Avertissement opposable : si le
mouvement restant net s'avère être celui des territoires déjà
rejetés par le projet (breakouts/fades antérieurs), FA sera
classé en conséquence — la nouveauté devra être démontrée, pas
affirmée. Aucun développement, aucun EA, aucun Gemini dans cette mission.
Le forward de mesure VEX peut continuer en parallèle, inchangé.
