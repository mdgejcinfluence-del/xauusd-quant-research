// VEX v1 - Configuration (portage fidele de vex/config.py, VEX-006 corrige VEX-007)
// Les valeurs par defaut sont celles du protocole fige VEX-004 (NON OPTIMISEES).
// Les parametres TO_CALIBRATE conservent ce statut: ne pas les "optimiser".
struct VexConfig
{
   int    rv_window_bars;       // 12
   int    profile_days;         // 60
   int    profile_min_obs;      // 10
   int    percentile_days;      // 20
   int    pct_min_obs;          // 500
   double score_on;             // 2.0
   double score_hold;           // 1.5
   double score_decay;          // 1.0
   int    refractory_bars;      // 12
   double jump_share_max;       // 0.5
   double q_compression;        // 0.20
   double q_normal;             // 0.50
   double maturity_amplitude_pct; // 0.80
   double efficiency_reflux_ratio; // 0.35 TO_CALIBRATE (corrige VEX-007)
   int    max_gap_seconds;      // 600
   bool   degraded_slots_enabled; // false (observation etude, non universel)
   int    degraded_slot_start_hour; // 21
   int    degraded_slot_end_hour;   // 23
   double spread_quantile_block;    // 0.99
   double uncertainty_max;      // 0.70 TO_CALIBRATE
   int    confirm_bars;         // 3 TO_CALIBRATE
   int    min_state_bars;       // 2 TO_CALIBRATE (6 dans le defaut Python de conception; voir note)
   int    unknown_max_bars;     // 12
   int    recovery_bars;        // 3
   int    warmup_bars;          // 12
   double cusum_k;              // 0.25 (journal seulement)
   double cusum_h;              // 1.0  (journal seulement)
   string engine_version;       // "VEX-1.0.0"
   void LoadDefaults()
   {
      rv_window_bars=12; profile_days=60; profile_min_obs=10; percentile_days=20;
      pct_min_obs=500; score_on=2.0; score_hold=1.5; score_decay=1.0; refractory_bars=12;
      jump_share_max=0.5; q_compression=0.20; q_normal=0.50; maturity_amplitude_pct=0.80;
      efficiency_reflux_ratio=0.35; max_gap_seconds=600; degraded_slots_enabled=false;
      degraded_slot_start_hour=21; degraded_slot_end_hour=23; spread_quantile_block=0.99;
      uncertainty_max=0.70; confirm_bars=3; min_state_bars=6; unknown_max_bars=12;
      recovery_bars=3; warmup_bars=12; cusum_k=0.25; cusum_h=1.0; engine_version="VEX-1.0.0";
   }
};
// NOTE DE PARITE: min_state_bars vaut 6 dans VexConfig Python (defaut conception);
// les tests Python utilisent une surcharge reduite. La valeur portee est celle du defaut Python.
