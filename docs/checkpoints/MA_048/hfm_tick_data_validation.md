# Validation des ticks HFM (etape A, via Kaggle)
Fichier Drive telecharge dans un notebook Kaggle (Internet active),
integrite verifiee: 950 768 533 octets, MD5 55e3293f69f400e4ec48bb95623ba4bc.
Format reel MT5: tabulations, colonnes DATE et TIME separees,
<BID>/<ASK>/<LAST>/<VOLUME>/<FLAGS>. 21 142 571 ticks du
2026-09-24 10:00:00.096 au 2026-11-30 11:03:03.871, 48 jours de
Parquet zstd (dataset Kaggle prive shalom5123/ma048-hfm-ticks-v2).
Bid vide sur 51 857 lignes, Ask vide sur 40 602: forward-fill
SEPARE applique avant tout calcul (100% de lignes valides apres).
Spread apres ffill: median 0,34 USD, p25 0,34, p75 0,36, p99 0,45
— quasi constant. Attention symbole: le fichier est nomme XAUUSD
(sans le suffixe c du compte XAUUSDc), ce qui peut expliquer une
partie des ecarts prix de l'alignement.