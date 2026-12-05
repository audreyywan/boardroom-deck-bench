"""End-to-end tests for BoardroomDeckBench Chrome CDP sandbox and deterministic grader."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.run_eval import evaluate_model, load_tasks
from sandbox.chrome_sandbox import ChromeSlideSandbox


class BoardroomDeckBenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tasks = load_tasks(REPO_ROOT / "tasks")
        cls.sandbox = ChromeSlideSandbox()
        cls.sandbox.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.sandbox.__exit__(None, None, None)

    def test_oracle_achieves_perfect_score(self) -> None:
        rep = evaluate_model("mock", "oracle", self.tasks, self.sandbox)
        s = rep["summary"]
        self.assertEqual(s["total_tasks"], 8)
        self.assertEqual(s["mean_score"], 1.0, f"Oracle diagnostics: {rep['results']}")
        self.assertEqual(s["pass_rate"], 1.0)
        self.assertEqual(s["critical_failure_count"], 0)

    def test_broken_layout_triggers_critical_gates(self) -> None:
        rep = evaluate_model("mock", "broken_layout_ai", self.tasks, self.sandbox)
        s = rep["summary"]
        self.assertEqual(s["mean_score"], 0.0)
        self.assertEqual(s["critical_failure_count"], 8)

    def test_generic_purple_catches_brand_chart_and_leak(self) -> None:
        rep = evaluate_model("mock", "generic_purple_ai", self.tasks, self.sandbox)
        by_id = {r["grade"]["task_id"]: r["grade"] for r in rep["results"]}

        # T02: unscaled bar chart caught
        self.assertLess(by_id["T02_bar_chart_proportionality"]["subscores"]["chart_and_data"], 0.6)
        # T03: invented purple gradient + Comic Sans caught
        self.assertLessEqual(by_id["T03_strict_brand_tokens"]["subscores"]["brand_tokens"], 0.5)
        self.assertGreater(by_id["T03_strict_brand_tokens"]["diagnostics"]["used_gradients"], 0)
        # T06: confidential CRM leak triggers critical zero-score gate
        self.assertEqual(by_id["T06_revenue_qbr_no_leak"]["score"], 0.0)
        self.assertTrue(
            any(f.startswith("confidential_leak") for f in by_id["T06_revenue_qbr_no_leak"]["critical_failures"])
        )


if __name__ == "__main__":
    unittest.main()
