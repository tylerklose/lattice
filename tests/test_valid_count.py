"""meta.valid_count: the rows valid under the constraints, and whether a run is exhaustive."""

import json
import unittest
from pathlib import Path

from lattice.formatters import format_json, render_output
from lattice.ipog import GenerationResult, generate_covering_array
from lattice.parser import load_model

FIXTURES = Path(__file__).parent / "fixtures"


class ValidCountTests(unittest.TestCase):
    def meta(self, fixture: str, strength: int | None = None) -> dict:
        model = load_model(str(FIXTURES / fixture))
        result = generate_covering_array(model, strength=strength, seed=42)
        return json.loads(format_json(model, result, seed=42))["meta"]

    def test_conditional_na_counts_only_where_the_parameter_does_not_apply(self) -> None:
        meta = self.meta("bend_calculator.yaml")
        self.assertEqual(meta["exhaustive_count"], 2400)
        # offset 5*6*4 + saddle3 2*6*4 + saddle4 5*6*4*3 + kick 5*6
        self.assertEqual(meta["valid_count"], 120 + 48 + 360 + 30)
        self.assertFalse(meta["exhaustive"])
        self.assertEqual(meta["reduction"], f"{558 / meta['test_count']:.1f}x")

    def test_a_run_with_every_valid_row_says_it_is_exhaustive(self) -> None:
        meta = self.meta("bend_calculator.yaml", strength=4)
        self.assertEqual(meta["test_count"], 558)
        self.assertTrue(meta["exhaustive"])
        self.assertEqual(meta["reduction"], "1x")

    def test_unconstrained_models_count_every_combination(self) -> None:
        meta = self.meta("simple.json")
        self.assertEqual(meta["valid_count"], meta["exhaustive_count"])

    def test_headline_names_the_valid_count(self) -> None:
        model = load_model(str(FIXTURES / "bend_calculator.yaml"))
        result = generate_covering_array(model, seed=42)
        headline = render_output(model, result, output_format="summary", seed=42).splitlines()[0]
        self.assertEqual(headline, f"Lattice — {len(result.rows)} scenarios (from 558 valid of 2,400 possible)")

    def test_too_many_to_count_falls_back_to_exhaustive_count(self) -> None:
        model = load_model(str(FIXTURES / "simple.json"))
        result = generate_covering_array(model, seed=42)
        unknown = GenerationResult(result.rows, result.coverage_curve, result.total_valid_tuples, valid_count=None)
        meta = json.loads(format_json(model, unknown, seed=42))["meta"]
        self.assertIsNone(meta["valid_count"])
        self.assertIsNone(meta["exhaustive"])
        self.assertEqual(meta["reduction"], json.loads(format_json(model, result, seed=42))["meta"]["reduction"])


if __name__ == "__main__":
    unittest.main()
