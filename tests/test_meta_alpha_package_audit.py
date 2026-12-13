"""Static audit for the bundled META ALPHA MQL5 source tree (not a compiler)."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
EA = ROOT / "MQL5" / "Experts" / "META_ALPHA"
MAIN = EA / "META_ALPHA_FTMO.mq5"
INCLUDE_ROOT = ROOT / "MQL5" / "Include" / "META_ALPHA"
HEADERS = [
    INCLUDE_ROOT / "Core" / "Types.mqh",
    INCLUDE_ROOT / "Core" / "Logger.mqh",
    INCLUDE_ROOT / "Account" / "AccountEnv.mqh",
    INCLUDE_ROOT / "Indicators" / "Engines.mqh",
    INCLUDE_ROOT / "Risk" / "RiskManager.mqh",
    INCLUDE_ROOT / "Gemini" / "GeminiGate.mqh",
    INCLUDE_ROOT / "Execution" / "Execution.mqh",
    INCLUDE_ROOT / "Dashboard" / "Dashboard.mqh",
]


class MetaAlphaPackageAudit(unittest.TestCase):
    def test_expected_files_are_present_and_nonempty(self):
        for path in [MAIN, *HEADERS]:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file(), f"missing package file: {path}")
                self.assertGreater(path.stat().st_size, 0, f"empty package file: {path}")

    def test_custom_includes_resolve_from_mql5_include_root(self):
        sources = [MAIN, *HEADERS]
        include_pattern = re.compile(r'^\s*#include\s+["<]([^">]+)[">]', re.MULTILINE)
        for source in sources:
            text = source.read_text(encoding="utf-8")
            for include in include_pattern.findall(text):
                # This is a standard MetaTrader library include, not a package file.
                if include.casefold().startswith("trade\\"):
                    continue
                target = ROOT / "MQL5" / "Include" / Path(include.replace("\\", "/"))
                with self.subTest(source=source.relative_to(ROOT), include=include):
                    self.assertTrue(target.is_file(), f"unresolved local include: {target}")

    def test_every_header_has_an_include_guard(self):
        for header in HEADERS:
            text = header.read_text(encoding="utf-8")
            with self.subTest(header=header.relative_to(ROOT)):
                match = re.search(r"^#ifndef\s+(\w+)\s*\n#define\s+\1\b", text, re.MULTILINE)
                self.assertIsNotNone(match, "missing or inconsistent #ifndef/#define guard")

    def test_calendar_uses_mql5_calendar_value_time_field(self):
        engines = (INCLUDE_ROOT / "Indicators" / "Engines.mqh").read_text(encoding="utf-8")
        self.assertIn("values[i].time", engines)
        self.assertNotIn("values[i].datetime", engines)

    def test_filling_mode_is_symbol_aware_and_never_returns_for_market_execution(self):
        execution = (INCLUDE_ROOT / "Execution" / "Execution.mqh").read_text(encoding="utf-8")
        self.assertIn("SYMBOL_TRADE_EXEMODE", execution)
        self.assertIn("SYMBOL_ORDER_MODE", execution)
        self.assertIn("SYMBOL_FILLING_FOK", execution)
        self.assertIn("SYMBOL_FILLING_IOC", execution)
        self.assertIn("SYMBOL_TRADE_EXECUTION_MARKET", execution)
        self.assertNotIn("SYMBOL_FILLING_RETURN", execution)
        self.assertIn("filling = ORDER_FILLING_RETURN", execution)
        market_branch = execution.split("if(execution == SYMBOL_TRADE_EXECUTION_MARKET)", 1)[1].split("if(execution == SYMBOL_TRADE_EXECUTION_REQUEST", 1)[0]
        self.assertNotIn("ORDER_FILLING_RETURN", market_branch)
        self.assertIn("CountMaPositions(const string symbol)", execution)
        self.assertIn("HasForeignPositions()", execution)
        self.assertIn("Send(const MA_Proposal", execution)

    def test_safety_components_remain_in_source(self):
        main = MAIN.read_text(encoding="utf-8")
        execution = (INCLUDE_ROOT / "Execution" / "Execution.mqh").read_text(encoding="utf-8")
        account = (INCLUDE_ROOT / "Account" / "AccountEnv.mqh").read_text(encoding="utf-8")
        risk = (INCLUDE_ROOT / "Risk" / "RiskManager.mqh").read_text(encoding="utf-8")
        gemini = (INCLUDE_ROOT / "Gemini" / "GeminiGate.mqh").read_text(encoding="utf-8")
        self.assertIn("InpMode = MA_OBSERVATION", main)
        self.assertIn("OrderCalcProfit", execution)
        self.assertIn("OrderCheck", execution)
        self.assertIn("OrderSend", execution)
        self.assertIn("HasForeignPositions", execution)
        self.assertIn("DetectInitialCapitalFromHistory", account)
        self.assertIn("isGoldUsd", account)
        self.assertIn("InpInitialCapitalManual", main)
        self.assertIn("GlobalVariableSet", risk)
        self.assertIn("providerDailyLossPct", risk)
        self.assertIn("geminiOk", main)
        self.assertIn("return \"Cle Gemini absente", gemini)
        self.assertIn("InpMode == MA_LIVE_ARMED", main)


if __name__ == "__main__":
    unittest.main()
