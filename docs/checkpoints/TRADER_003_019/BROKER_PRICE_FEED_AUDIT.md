# Audit du flux de prix du broker
Aucun historique tick du broker de TRADER_003 n est present dans les
ressources autorisees (ni export MT4, ni historique de terminal, ni
archive de cotations): seul le releve de transactions existe. En
revanche les PRIX D EXECUTION du releve permettent de mesurer l ecart
entre le flux du broker et Dukascopy aux instants alignes: ecart
median contre le cote executable Dukascopy de 0.11bp (ouvertures
octobre) a 0.55bp (ouvertures novembre), p90 absolu <=
2.6bp; spreads Dukascopy medians ~1,3bp. Les flux sont
donc proches a l echelle des decisions (amplitudes discriminantes de
10-30bp): un ecart de flux de 0,1-0,6bp ne peut pas transformer les
configurations ignorees en configurations declenchantes. L hypothese
'flux broker' est fortement affaiblie comme explication principale,
sans etre logiquement exclue au niveau du tick individuel.