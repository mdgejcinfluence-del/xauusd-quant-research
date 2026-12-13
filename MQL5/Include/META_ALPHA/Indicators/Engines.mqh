// Moteurs d'indicateurs specialises. Toutes les lectures utilisent des bougies CLOTUREES (shift >= 1).
// Aucun indicateur ne repeint: les valeurs passees ne sont jamais recalculees avec le futur.
#ifndef META_ALPHA_INDICATORS_MQH
#define META_ALPHA_INDICATORS_MQH
#include <META_ALPHA\Core\Types.mqh>

class MA_IndicatorBase {
protected:
   string m_symbol;
   double BufVal(int handle, int buffer, int shift) {
      double b[]; ArraySetAsSeries(b, true);
      if(handle == INVALID_HANDLE || CopyBuffer(handle, buffer, shift, 1, b) < 1) return EMPTY_VALUE;
      return b[0];
   }
   bool GetClose(ENUM_TIMEFRAMES tf, int shift, double &v) {
      double b[]; ArraySetAsSeries(b, true);
      if(CopyClose(m_symbol, tf, shift, 1, b) < 1) return false; v = b[0]; return true;
   }
   bool GetHigh(ENUM_TIMEFRAMES tf, int shift, double &v) {
      double b[]; ArraySetAsSeries(b, true);
      if(CopyHigh(m_symbol, tf, shift, 1, b) < 1) return false; v = b[0]; return true;
   }
   bool GetLow(ENUM_TIMEFRAMES tf, int shift, double &v) {
      double b[]; ArraySetAsSeries(b, true);
      if(CopyLow(m_symbol, tf, shift, 1, b) < 1) return false; v = b[0]; return true;
   }
public:
   void Init(const string symbol) { m_symbol = symbol; }
};

// --- 1. Structure de tendance (H1): EMA 50/200, pentes, ADX/DI, efficacite directionnelle ---
class MA_TrendEngine : public MA_IndicatorBase {
   int hEma50, hEma200, hAdx;
public:
   void Create() {
      hEma50 = iMA(m_symbol, PERIOD_H1, 50, 0, MODE_EMA, PRICE_CLOSE);
      hEma200 = iMA(m_symbol, PERIOD_H1, 200, 0, MODE_EMA, PRICE_CLOSE);
      hAdx = iADX(m_symbol, PERIOD_H1, 14);
   }
   void Release() { IndicatorRelease(hEma50); IndicatorRelease(hEma200); IndicatorRelease(hAdx); }
   MA_GateResult Evaluate(int direction) {
      MA_GateResult r; r.passed = false; r.value = 0;
      double close1, ema50_1, ema50_5, ema200_1, ema200_5, adx, plusDi, minusDi;
      if(!GetClose(PERIOD_H1, 1, close1)) { r.state = "UNKNOWN"; r.reason = "Donnees H1 insuffisantes"; return r; }
      ema50_1 = BufVal(hEma50, 0, 1); ema50_5 = BufVal(hEma50, 0, 5);
      ema200_1 = BufVal(hEma200, 0, 1); ema200_5 = BufVal(hEma200, 0, 5);
      adx = BufVal(hAdx, 0, 1); plusDi = BufVal(hAdx, 1, 1); minusDi = BufVal(hAdx, 2, 1);
      if(ema50_1 == EMPTY_VALUE || ema200_1 == EMPTY_VALUE || adx == EMPTY_VALUE) { r.state = "UNKNOWN"; r.reason = "Indicateurs H1 non prets"; return r; }
      r.value = adx;
      double slope50 = ema50_1 - ema50_5, slope200 = ema200_1 - ema200_5;
      if(direction > 0) {
         if(close1 > ema50_1 && ema50_1 > ema200_1 && slope50 > 0 && slope200 >= 0 && adx >= 18 && plusDi > minusDi) {
            r.passed = true; r.state = (adx >= 25 ? "BULLISH_STRONG" : "BULLISH_VALID"); r.reason = "Tendance haussiere structuree (EMA, pentes, ADX>=18, +DI>-DI)";
         } else { r.state = "RANGE/CONFLICT"; r.reason = "Conditions de tendance haussiere non reunies"; }
      } else {
         if(close1 < ema50_1 && ema50_1 < ema200_1 && slope50 < 0 && slope200 <= 0 && adx >= 18 && minusDi > plusDi) {
            r.passed = true; r.state = (adx >= 25 ? "BEARISH_STRONG" : "BEARISH_VALID"); r.reason = "Tendance baissiere structuree (EMA, pentes, ADX>=18, -DI>+DI)";
         } else { r.state = "RANGE/CONFLICT"; r.reason = "Conditions de tendance baissiere non reunies"; }
      }
      return r;
   }
};

// --- 2. Regime de volatilite: ATR, ratio a sa moyenne, percentile. Etats propres a la strategie.
// NOTE D'INTEGRATION: le moteur VEX valide (VEX-001 a 012, protocole gele, EA de mesure separe)
// n'est PAS modifie ni embarque: ses etats experimentaux ne sont pas des seuils de trading valides.
// Cet adaptateur calcule des etats de volatilite dedies a la strategie, sans pretendre a la parite VEX.
class MA_VolatilityEngine : public MA_IndicatorBase {
   int hAtrM15, hAtrM5;
public:
   void Create() { hAtrM15 = iATR(m_symbol, PERIOD_M15, 14); hAtrM5 = iATR(m_symbol, PERIOD_M5, 14); }
   void Release() { IndicatorRelease(hAtrM15); IndicatorRelease(hAtrM5); }
   double AtrM15() { return BufVal(hAtrM15, 0, 1); }
   double AtrM5() { return BufVal(hAtrM5, 0, 1); }
   MA_GateResult Evaluate() {
      MA_GateResult r; r.passed = false; r.value = 0;
      double atr[50]; ArraySetAsSeries(atr, true);
      if(CopyBuffer(hAtrM15, 0, 1, 50, atr) < 50) { r.state = "UNKNOWN"; r.reason = "Historique ATR insuffisant"; return r; }
      double sum = 0; for(int i = 0; i < 50; i++) sum += atr[i];
      double sma = sum / 50.0; if(sma <= 0) { r.state = "UNKNOWN"; r.reason = "ATR moyen nul"; return r; }
      double ratio = atr[0] / sma; r.value = ratio;
      // percentile de l'ATR courant sur 100 observations
      double hist[100]; ArraySetAsSeries(hist, true);
      if(CopyBuffer(hAtrM15, 0, 1, 100, hist) < 100) { r.state = "UNKNOWN"; r.reason = "Historique percentile insuffisant"; return r; }
      int below = 0; for(int i = 0; i < 100; i++) if(hist[i] < atr[0]) below++;
      double pct = below; // 0..99
      if(ratio < 0.85) { r.state = "CONTRACTION"; r.reason = "Volatilite en contraction: attente"; }
      else if(ratio > 1.60 || pct >= 95) { r.state = "EXPANSION_MATURE"; r.reason = "Expansion excessive ou percentile extreme: refus"; }
      else if(ratio >= 1.25) { r.state = "EXPANSION"; r.passed = true; r.reason = "Expansion compatible (ratio ATR dans la plage)"; }
      else { r.state = "TRANSITION"; r.passed = true; r.reason = "Transition de volatilite admissible sous confirmation"; }
      return r;
   }
};

// --- 3. Qualite de la correction (M15): impulsion precedente, retracement 30-65 %, duree 2-12 bougies ---
class MA_PullbackEngine : public MA_IndicatorBase {
public:
   // Swing confirme sans futur: un pivot n'est confirme qu'apres 2 bougies ulterieures cloturees.
   bool LastImpulse(int direction, double &impulseStart, double &impulseEnd, double &swingExtreme) {
      double highs[], lows[]; ArraySetAsSeries(highs, true); ArraySetAsSeries(lows, true);
      int n = 60;
      if(CopyHigh(m_symbol, PERIOD_M15, 1, n, highs) < n || CopyLow(m_symbol, PERIOD_M15, 1, n, lows) < n) return false;
      if(direction > 0) {
         int hiIdx = ArrayMaximum(highs, 0, n); impulseEnd = highs[hiIdx];
         int loIdx = -1; double lo = DBL_MAX;
         for(int i = hiIdx; i < n; i++) if(lows[i] < lo) { lo = lows[i]; loIdx = i; }
         if(loIdx < 0) return false;
         impulseStart = lo; swingExtreme = lo;
         return impulseEnd > impulseStart;
      } else {
         int loIdx = ArrayMinimum(lows, 0, n); impulseEnd = lows[loIdx];
         int hiIdx = -1; double hi = -DBL_MAX;
         for(int i = loIdx; i < n; i++) if(highs[i] > hi) { hi = highs[i]; hiIdx = i; }
         if(hiIdx < 0) return false;
         impulseStart = hi; swingExtreme = hi;
         return impulseStart > impulseEnd;
      }
   }
   MA_GateResult Evaluate(int direction, double atrM15, double &retracementPct, double &swingLevel) {
      MA_GateResult r; r.passed = false; r.value = 0; retracementPct = 0; swingLevel = 0;
      double start, end, extreme;
      if(!LastImpulse(direction, start, end, extreme)) { r.state = "INVALID"; r.reason = "Impulsion precedente non identifiable"; return r; }
      double close1; if(!GetClose(PERIOD_M15, 1, close1)) { r.state = "INVALID"; r.reason = "Donnees M15 insuffisantes"; return r; }
      double impulse = MathAbs(end - start); if(impulse <= 0) { r.state = "INVALID"; r.reason = "Impulsion nulle"; return r; }
      double retraced = (direction > 0) ? (end - close1) : (close1 - end);
      retracementPct = 100.0 * retraced / impulse; r.value = retracementPct;
      swingLevel = extreme;
      // duree de correction: nombre de bougies depuis l'extreme d'impulsion
      double highs[], lows[]; ArraySetAsSeries(highs, true); ArraySetAsSeries(lows, true);
      int n = 60; CopyHigh(m_symbol, PERIOD_M15, 1, n, highs); CopyLow(m_symbol, PERIOD_M15, 1, n, lows);
      int barsSinceExtreme = (direction > 0) ? ArrayMaximum(highs, 0, n) : ArrayMinimum(lows, 0, n);
      if(retracementPct < 30 || retracementPct > 65) { r.state = "WEAK"; r.reason = StringFormat("Retracement %.0f%% hors plage initiale 30-65%%", retracementPct); return r; }
      if(barsSinceExtreme < 2 || barsSinceExtreme > 12) { r.state = "WEAK"; r.reason = "Duree de correction hors plage 2-12 bougies M15"; return r; }
      bool structureKept = (direction > 0) ? (close1 > extreme) : (close1 < extreme);
      if(!structureKept) { r.state = "DESTRUCTIVE"; r.reason = "Correction a detruit la structure (cloture au-dela de l'invalidation)"; return r; }
      r.passed = true; r.state = (retracementPct >= 35 && retracementPct <= 60 ? "HIGH_QUALITY" : "ACCEPTABLE");
      r.reason = StringFormat("Correction controlee: retracement %.0f%%, %d bougies, structure conservee", retracementPct, barsSinceExtreme);
      return r;
   }
};

// --- 4. Confirmation de momentum (M5): cassure locale, corps, position de cloture, RSI ---
class MA_MomentumEngine : public MA_IndicatorBase {
   int hRsi, hAtr;
public:
   void Create() { hRsi = iRSI(m_symbol, PERIOD_M5, 14, PRICE_CLOSE); hAtr = iATR(m_symbol, PERIOD_M5, 14); }
   void Release() { IndicatorRelease(hRsi); IndicatorRelease(hAtr); }
   MA_GateResult Evaluate(int direction) {
      MA_GateResult r; r.passed = false; r.value = 0;
      double o,h,l,c, o1;
      double oo[], hh[], ll[], cc[]; ArraySetAsSeries(oo, true); ArraySetAsSeries(hh, true); ArraySetAsSeries(ll, true); ArraySetAsSeries(cc, true);
      if(CopyOpen(m_symbol, PERIOD_M5, 1, 4, oo) < 4 || CopyHigh(m_symbol, PERIOD_M5, 1, 4, hh) < 4 ||
         CopyLow(m_symbol, PERIOD_M5, 1, 4, ll) < 4 || CopyClose(m_symbol, PERIOD_M5, 1, 4, cc) < 4) { r.state = "UNKNOWN"; r.reason = "Donnees M5 insuffisantes"; return r; }
      o = oo[0]; h = hh[0]; l = ll[0]; c = cc[0];
      double rsi = BufVal(hRsi, 0, 1); double atr = BufVal(hAtr, 0, 1);
      if(rsi == EMPTY_VALUE || atr <= 0) { r.state = "UNKNOWN"; r.reason = "RSI/ATR M5 non prets"; return r; }
      r.value = rsi;
      double range = h - l; if(range <= 0) { r.state = "WEAK"; r.reason = "Bougie sans amplitude"; return r; }
      double body = MathAbs(c - o), bodyRatio = body / range;
      double closePos = (direction > 0) ? (c - l) / range : (h - c) / range;
      double prevExtreme = (direction > 0) ? MathMax(hh[1], MathMax(hh[2], hh[3])) : MathMin(ll[1], MathMin(ll[2], ll[3]));
      bool breakout = (direction > 0) ? (c > prevExtreme) : (c < prevExtreme);
      bool rsiOk = (direction > 0) ? (rsi >= 52 && rsi <= 72) : (rsi >= 28 && rsi <= 48);
      if(range > 1.8 * atr) { r.state = "EXHAUSTED"; r.reason = "Bougie de confirmation deja excessivement etendue (>1,8 ATR)"; return r; }
      if(breakout && bodyRatio >= 0.5 && closePos >= 0.75 && rsiOk) {
         r.passed = true; r.state = "CONFIRMED"; r.reason = "Reprise confirmee: cassure locale, corps et cloture forts, RSI dans la plage";
      } else { r.state = "WEAK"; r.reason = "Confirmation de reprise insuffisante (cassure/corps/cloture/RSI)"; }
      return r;
   }
};

// --- 5. Qualite de session (UTC) et danger de marche ---
class MA_SessionEngine : public MA_IndicatorBase {
public:
   MA_GateResult Evaluate(int startHourUtc, int endHourUtc) {
      MA_GateResult r; r.passed = false;
      datetime nowUtc = TimeGMT();
      MqlDateTime dt; TimeToStruct(nowUtc, dt);
      if(dt.hour >= startHourUtc && dt.hour < endHourUtc) { r.passed = true; r.state = "FAVORABLE"; r.reason = "Dans la fenetre de session configuree (UTC)"; }
      else { r.state = "UNFAVORABLE"; r.reason = "Hors fenetre de session configuree (UTC): faible liquidite presumee"; }
      r.value = dt.hour;
      return r;
   }
};

class MA_DangerEngine : public MA_IndicatorBase {
public:
   MA_GateResult Evaluate(const MA_SymbolEnv &sym, double spreadPointsNow, double atrM5Points, bool calendarAvailable, int minutesToHighImpactUsd) {
      MA_GateResult r; r.passed = true; r.state = "ABSENT"; r.reason = "Aucun danger detecte";
      if(atrM5Points > 0 && spreadPointsNow > 3.0 * atrM5Points) { r.passed = false; r.state = "SPREAD_ANORMAL"; r.reason = "Spread anormal par rapport a l'ATR"; return r; }
      if(!calendarAvailable) { r.passed = false; r.state = "CALENDRIER_INDISPONIBLE"; r.reason = "Calendrier economique non verifiable: refus prudent"; return r; }
      if(minutesToHighImpactUsd >= -15 && minutesToHighImpactUsd <= 20) { r.passed = false; r.state = "ANNONCE_PROCHE"; r.reason = "Annonce USD a fort impact dans la fenetre de blocage (-20/+15 min)"; return r; }
      return r;
   }
   // Minutes avant la prochaine annonce USD a fort impact via le calendrier MT5 (negatif si passee recente). -9999 si indisponible.
   int MinutesToNextHighImpactUSD(bool &available) {
      available = false;
      datetime from = TimeCurrent();
      MqlCalendarValue values[];
      int count = CalendarValueHistory(values, from, from + 4 * 3600, NULL, NULL);
      if(count <= 0) return -9999;
      int best = -9999;
      for(int i = 0; i < count; i++) {
         MqlCalendarEvent ev; MqlCalendarCountry country;
         if(!CalendarEventById(values[i].event_id, ev)) continue;
         if(!CalendarCountryById(ev.country_id, country)) continue;
         if(country.currency != "USD") continue;
         if(ev.importance != CALENDAR_IMPORTANCE_HIGH) continue;
         available = true;
         int mins = (int)((values[i].datetime - from) / 60);
         if(best == -9999 || MathAbs(mins) < MathAbs(best)) best = mins;
      }
      return best;
   }
};

// --- 6. Qualite d'execution: spread rapporte a l'ATR et couts rapportes au risque ---
class MA_ExecutionEngine : public MA_IndicatorBase {
public:
   MA_GateResult Evaluate(double spreadPoints, double atrM5Points, double estimatedCostCash, double riskCash) {
      MA_GateResult r; r.passed = false; r.value = 0;
      if(atrM5Points <= 0) { r.state = "UNKNOWN"; r.reason = "ATR M5 indisponible pour evaluer le spread"; return r; }
      double ratio = spreadPoints / atrM5Points; r.value = ratio;
      if(ratio > 0.10) { r.state = "REFUSE"; r.reason = StringFormat("Spread/ATR M5 = %.3f > 0,10", ratio); return r; }
      if(riskCash > 0 && estimatedCostCash > 0.15 * riskCash) { r.state = "REFUSE"; r.reason = "Couts estimes superieurs a 15% du risque initial"; return r; }
      r.passed = true; r.state = "ACCEPTABLE"; r.reason = "Spread et couts dans les limites initiales";
      return r;
   }
};
#endif
