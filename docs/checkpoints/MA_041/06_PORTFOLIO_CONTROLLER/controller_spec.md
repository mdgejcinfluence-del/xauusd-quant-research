# Controleur global de portefeuille (architecture de recherche, REF-C intact)
Specification: couche independante au-dessus de tout flux, pouvant
REFUSER une entree valide si (i) l exposition brute totale
depasserait le plafond, (ii) l exposition par direction depasserait
son budget, (iii) le nombre de positions simultanees depasserait le
plafond, (iv) la marge libre passerait sous la reserve. Exposition
nette faible ne vaut jamais preuve de risque faible: seuls le brut
et le latent contraignent. Test en surcouche sur les paniers de
l architecture B (mars-sept.): brut <= 0,08 refuse 38 paniers et
ameliore le net de -49,21 a -41,39 USD; brut <= 0,05: -45,43;
plafonds par direction et de simultaneite: jamais liants ici.
Verdict: le controleur borne l exposition comme prevu mais ne cree
pas d esperance (il filtre une esperance negative); il est RETENU
comme infrastructure obligatoire de tout futur moteur, rejete
comme source d edge. Approximation documentee: surcouche sur
paniers precomputes, sans re-simulation des trajectoires refusees.