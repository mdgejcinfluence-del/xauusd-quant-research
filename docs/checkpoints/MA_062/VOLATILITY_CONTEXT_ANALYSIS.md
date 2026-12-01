# Contexte de volatilite (Axe B, features MA-061 inchangees)
Terciles de range_15m (seuils dev: 5,54 / 8,27 USD). Les
instants proches des entrees du trader se concentrent en
volatilite elevee: 0,53% des candidats dev (0,39% test)
contre 0,11% (0,04%) en volatilite basse — relation stable.
MAIS le moteur, lui, y realise sa pire expectancy totale
(-0,0049 dev; -0,0011 test) et ses hard stops les plus
frequents (0,83-0,91%): le contexte ou le trader entre est
celui ou notre gestion souffre le plus. Usage legitime:
filtre de risque/contexte (savoir quand le trader est
susceptible d'etre actif, et quand nos queues grossissent),
jamais un declencheur d'entree — les deux lectures sont
explicites et ne doivent pas etre confondues.