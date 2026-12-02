# Audit de la reconstruction des prix (question 5)
Ce qui est mesure (MA-068): decalage serveur HFM de -3 h
trouve par correlation (auparavant, a lag minute, corr ~0,006:
les flux semblaient independants alors qu'ils etaient
desalignes); apres alignement corr 1 min = 0,575; volatilite
1 min externe 0,000331 contre HFM 0,000350; spread median
externe 0,70 contre HFM 0,34. Ce qui n'est pas mesure: les
ecarts de niveau apres alignement (le CSV publie des ecarts
avant alignement, non interpretables), le comportement dans
les mouvements rapides au tick pres, l'ecart de contrat
XAUUSD/XAUUSDc. Sensibilite: les trois scenarios de spread
(central/prudent/defavorable) donnent des cumuls quasi
identiques — les conclusions MA-068 ne dependent donc pas du
spread reconstruit; elles dependent de la dynamique des prix
externes elle-meme (corr 0,58). Verdict d'audit: la
reconstruction suffit a refuter la persistance de l'avantage
(les pertes sont trop larges et trop repetees pour etre un
artefact de spread), mais elle ne suffirait pas a certifier
un avantage positif s'il etait apparu. Aucun double comptage
de spread (R1 sur mid externe); commissions/swaps inconnus =
couts minorants, donc pertes plutot sous-estimees.