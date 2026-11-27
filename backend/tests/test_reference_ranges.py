import csv
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from src.analysis.clinical_validation import classify
from src.extraction.normalize_results import normalize_results
from src.ocr.report_extractor import extract_parameters


class ReportReferenceRangeTests(unittest.TestCase):
    def test_extracts_a_labeled_interval_without_treating_it_as_the_result(self):
        cases = [
            "Hemoglobin 13.2 g/dL (reference range: 12.0 - 16.0)",
            "Hemoglobin reference range 12.0 - 16.0; result 13.2 g/dL",
        ]
        for line in cases:
            with self.subTest(line=line):
                result = extract_parameters(line, page_number=1)[0]
                self.assertEqual(result["value"], 13.2)
                self.assertEqual(result["reference_low"], 12.0)
                self.assertEqual(result["reference_high"], 16.0)

    def test_report_ranges_are_normalized_in_common_cbc_scales(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input.csv"
            output = root / "normalized.csv"
            rows = [
                {"parameter": "Hemoglobin", "value": 13.2, "reference_low": 12, "reference_high": 16},
                {"parameter": "Total Leucocyte Count", "value": 7, "reference_low": 4, "reference_high": 11},
                {"parameter": "Total Leucocyte Count", "value": 7000, "reference_low": 4000, "reference_high": 11000},
                {"parameter": "Platelets", "value": 3, "reference_low": 1.5, "reference_high": 4.5},
                {"parameter": "Platelets", "value": 300, "reference_low": 150, "reference_high": 450},
            ]
            with source.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

            normalized = normalize_results(source, output)

            expected = [
                (13.2, 12, 16),
                (7, 4, 11),
                (7, 4, 11),
                (300, 150, 450),
                (300, 150, 450),
            ]
            actual = list(
                zip(
                    normalized["normalized_value"],
                    normalized["normalized_reference_low"],
                    normalized["normalized_reference_high"],
                )
            )
            for values, expected_values in zip(actual, expected):
                self.assertEqual(tuple(values), expected_values)

    def test_absent_report_ranges_are_not_replaced_with_generic_ranges(self):
        row = pd.Series(
            {
                "parameter": "Hemoglobin",
                "normalized_value": 13.2,
                "normalized_reference_low": float("nan"),
                "normalized_reference_high": float("nan"),
            }
        )
        self.assertEqual(classify(row), "REFERENCE_NOT_AVAILABLE")


if __name__ == "__main__":
    unittest.main()
