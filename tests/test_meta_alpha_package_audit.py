"""Static audit for the bundled META ALPHA MQL5 source tree (not a compiler)."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
EA = ROOT / "MQL5" / "Experts" / "META_ALPHA"
MAIN = EA / "META_ALPHA_FTMO.mq5"
HEADERS = [
    EA / "Include" / "Core" / "Types.mqh",
    EA / "Include" / "Core" / "Logger.mqh",
    EA / "Include" / "Account" / "AccountEnv.mqh",
    EA / "Include" / "Indicators" / "Engines.mqh",
    EA / "Include" / "Risk" / "RiskManager.mqh",
    EA / "Include" / "Gemini" / "GeminiGate.mqh",
    EA / "Include" / "Execution" / "Execution.mqh",
    EA / "Include" / "Dashboard" / "Dashboard.mqh",
]


class MetaAlphaPackageAudit(unittest.TestCase):
    def test_expected_files_are_present_and_nonempty(self):
        for path in [MAIN, *HEADERS]:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file(), f"missing package file: {path}")
                self.assertGreater(path.stat().st_size, 0, f"empty package file: {path}")

    def test_all_local_includes_resolve_from_the_including_file(self):
        sources = [MAIN, *HEADERS]
        include_pattern = re.compile(r'^\s*#include\s+["<]([^">]+)[">]', re.MULTILINE)
        for source in sources:
            text = source.read_text(encoding="utf-8")
            for include in include_pattern.findall(text):
                # This is a standard MetaTrader library include, not a package file.
                if include.casefold().startswith("trade\\"):
                    continue
                target = source.parent / Path(include.replace("\\", "/"))
                with self.subTest(source=source.relative_to(ROOT), include=include):
                    self.assertTrue(target.is_file(), f"unresolved local include: {target}")

    def test_every_header_has_an_include_guard(self):
        for header in HEADERS:
            text = header.read_text(encoding="utf-8")
            with self.subTest(header=header.relative_to(ROOT)):
                match = re.search(r"^#ifndef\s+(\w+)\s*\n#define\s+\1\b", text, re.MULTILINE)
                self.assertIsNotNone(match, "missing or inconsistent #ifndef/#define guard")

    def test_safety_components_remain_in_source(self):
        main = MAIN.read_text(encoding="utf-8")
        execution = (EA / "Include" / "Execution" / "Execution.mqh").read_text(encoding="utf-8")
        account = (EA / "Include" / "Account" / "AccountEnv.mqh").read_text(encoding="utf-8")
        risk = (EA / "Include" / "Risk" / "RiskManager.mqh").read_text(encoding="utf-8")
        gemini = (EA / "Include" / "Gemini" / "GeminiGate.mqh").read_text(encoding="utf-8")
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
