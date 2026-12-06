# CONTRADICTIONS ET DÉBATS (confrontation exigée)
1. Sophistiqué vs simple : la théorie donne l'optimalité à CUSUM
   (cas gaussien, saut connu) ; les simulations sous queues
   épaisses et les synthèses récentes placent un seuil sur
   volatilité roulante près de la même courbe délai/fausses
   alertes. Retenu : les deux candidats restent en compétition
   dans l'étude ; aucun n'est « supérieur » par décret (D8 différée).
2. Académique vs praticiens sur le délai : les praticiens se
   plaignent d'ATR « trop lent » et bricolent des ratios rapides ;
   la théorie répond que le délai est borné par σ²/κ²·log(1/α) :
   on ne peut pas détecter vite un petit changement sans payer en
   fausses alertes. Le bricolage déplace le point sur la courbe,
   il ne casse pas la courbe. Retenu : publier la courbe, pas un point.
3. Squeeze « fonctionne » (témoignages) vs rejeté chez nous (MA) :
   les témoignages portent sur la DESCRIPTION (la volatilité
   repart après compression — vrai) ; nos rejets portent sur
   l'EXPLOITATION nette de coûts en breakout. Les deux peuvent
   être vrais simultanément : c'est toute la distinction
   phénomène/stratégie de la mission.
4. Futures vs CFD : mécanismes démontrés sur futures (volume,
   carnet) transposés au CFD sans revalidation (ETUDE-VOLUME-001 :
   correspondance PARTIELLE). Retenu : F13, revalidation obligatoire.
5. Estimateurs de range « efficaces » (théorie diffusion pure)
   vs fragilité aux sauts/gaps (pratique) : retenus en contrôle
   croisé uniquement, jamais en mesure principale.
6. États durs vs probabilités : HMM/BOCPD donnent des probabilités
   honnêtes ; les machines à états dures sont auditives et
   journalisables. Retenu : états durs POUR LE JOURNAL, score
   d'incertitude attaché (module Uncertainty), pas de probabilité
   décorative non calibrée.
