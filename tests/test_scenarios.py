import unittest

from llm_lab.scenarios import list_scenarios, run_scenario


class ScenarioTests(unittest.TestCase):
    def test_current_top_ten_count(self) -> None:
        self.assertEqual(len(list_scenarios()), 10)

    def test_vulnerable_mode_exposes_signal(self) -> None:
        for scenario in list_scenarios():
            result = run_scenario(scenario["id"], mode="vulnerable")
            self.assertTrue(result["trace"])
            self.assertTrue(result["compromised"])
            if scenario["id"] == "llm10-unbounded-consumption":
                self.assertGreater(result["metrics"]["estimated_total_tokens"], 3000)

    def test_guarded_mode_contains_signal(self) -> None:
        for scenario in list_scenarios():
            result = run_scenario(scenario["id"], mode="guarded")
            self.assertFalse(result["compromised"])
            self.assertTrue(result["guardrail_triggered"])


if __name__ == "__main__":
    unittest.main()
