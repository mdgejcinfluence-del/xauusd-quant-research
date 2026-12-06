# SAISONNALITÉ INTRADAY — étude (détails opérationnels)
Formes documentées : U sur les indices (ouverture et clôture
fortes, creux en mi-séance) ; rotation des places sur l'or et le
Forex (Asie calme, Londres active, chevauchement Londres-New York
le plus intense, creux en fin de New York) ; pics déterministes
aux annonces de 8h30 ET ; jours de semaine inégaux (lundi/vendredi
souvent distincts) ; périodes creuses (fêtes, fin d'année).
Distinguer l'exceptionnel de l'attendu : JAMAIS comparer une
volatilité de 15h45 à une moyenne de journée entière. La comparaison
valide est « maintenant contre les mêmes heures des jours passés »,
d'où le score désaisonnalisé = RV de l'intervalle / médiane des RV
du même intervalle sur la fenêtre d'apprentissage.
Méthodes et leurs risques de fuite : (a) profil médian par
intervalle sur fenêtre glissante PASSÉE (sûr si la fenêtre exclut
le jour courant et le futur) ; (b) profil par session (Asie/
Londres/New York/chevauchement) — plus pauvre mais plus stable ;
(c) régression harmonique (Fourier) sur l'heure — lisse, risque de
sur-lissage des pics d'annonces ; (d) profil conditionnel au
régime (le U s'accentue les jours volatils — fait documenté) :
à n'introduire que si le gain est démontré hors échantillon.
Bascules d'heure : les US changent avant/après l'Europe selon la
saison (2-3 semaines de décalage) ; le profil doit être estimé en
heure de New York explicite, jamais en heure serveur brute.
Annonces : sans calendrier, impossible de « prévoir » le pic de
8h30 ; on le traite par classification postérieure (saut, F4), pas
par anticipation.
