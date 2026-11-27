import csv
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

from app.services.aiml_bridge import PipelineResult
from app.services.result_adapter import adapt_pipeline_result


class ResultAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_csv(self, filename, headers, rows):
        path = self.directory / filename
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_maps_actual_outputs_without_inventing_report_range(self):
        extracted = self.write_csv(
            "extracted.csv",
            ["parameter", "value", "page_number", "source_text"],
            [{"parameter": "Hemoglobin", "value": "19", "page_number": "2", "source_text": "private text"}],
        )
        validated = self.write_csv(
            "validated.csv",
            ["parameter", "value", "page_number"],
            [{"parameter": "Hemoglobin", "value": "19", "page_number": "2"}],
        )
        normalized = self.write_csv(
            "normalized.csv",
            ["parameter", "value", "normalized_value", "normalized_unit", "page_number"],
            [{"parameter": "Hemoglobin", "value": "19", "normalized_value": "19", "normalized_unit": "g/dL", "page_number": "2"}],
        )
        clinical = self.write_csv(
            "clinical.csv",
            ["parameter", "value", "page_number", "clinical_flag"],
            [{"parameter": "Hemoglobin", "value": "19", "page_number": "2", "clinical_flag": "ABOVE_REFERENCE"}],
        )
        anomaly = self.write_csv(
            "anomaly.csv",
            ["parameter", "value", "page_number", "status", "anomaly_result"],
            [{"parameter": "Hemoglobin", "value": "19", "page_number": "2", "status": "REQUIRES_CLINICAL_REVIEW", "anomaly_result": "UNUSUAL"}],
        )
        result = PipelineResult(
            report_id="report-1",
            output_dir=self.directory,
            extracted_csv=extracted,
            validated_csv=validated,
            normalized_csv=normalized,
            clinical_csv=clinical,
            anomaly_csv=anomaly,
            warnings=("Illustrative range warning",),
        )

        report = adapt_pipeline_result(
            result,
            filename="blood-report.pdf",
            uploaded_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
            pages_processed=2,
        )

        self.assertEqual(report.title, "blood-report.pdf")
        self.assertEqual(report.pages_processed, 2)
        self.assertEqual(report.parameters[0].numeric_value, 19)
        self.assertEqual(report.parameters[0].unit, "g/dL")
        self.assertEqual(report.parameters[0].status, "High")
        self.assertIsNone(report.parameters[0].range)
        self.assertEqual(report.parameters[0].range_source, "unavailable")
        self.assertEqual(report.parameters[0].source_page, 2)
        self.assertEqual(len(report.observations), 1)
        self.assertNotIn("private text", str(report.model_dump()))

    def test_multipage_parameter_values_keep_their_own_classifications(self):
        extracted = self.write_csv(
            "extracted.csv",
            ["parameter", "value", "page_number"],
            [
                {"parameter": "Hemoglobin", "value": "14", "page_number": "1"},
                {"parameter": "Hemoglobin", "value": "19", "page_number": "2"},
            ],
        )
        validated = self.write_csv("validated.csv", ["parameter", "value"], [])
        normalized = self.write_csv(
            "normalized.csv",
            ["parameter", "value", "normalized_value", "normalized_unit", "page_number"],
            [
                {"parameter": "Hemoglobin", "value": "14", "normalized_value": "14", "normalized_unit": "g/dL", "page_number": "1"},
                {"parameter": "Hemoglobin", "value": "19", "normalized_value": "19", "normalized_unit": "g/dL", "page_number": "2"},
            ],
        )
        clinical = self.write_csv(
            "clinical.csv",
            ["parameter", "value", "clinical_flag", "page_number"],
            [
                {"parameter": "Hemoglobin", "value": "14", "clinical_flag": "WITHIN_REFERENCE", "page_number": "1"},
                {"parameter": "Hemoglobin", "value": "19", "clinical_flag": "ABOVE_REFERENCE", "page_number": "2"},
            ],
        )
        result = PipelineResult("report-2", self.directory, extracted, validated, normalized, clinical, None, ())

        report = adapt_pipeline_result(
            result,
            filename="multi.pdf",
            uploaded_at=datetime.now(timezone.utc),
            pages_processed=2,
        )

        self.assertEqual([item.numeric_value for item in report.parameters], [14, 19])
        self.assertEqual([item.status for item in report.parameters], ["Normal", "High"])
        self.assertEqual([item.source_page for item in report.parameters], [1, 2])

    def test_missing_required_csv_columns_are_reported(self):
        extracted = self.write_csv("extracted.csv", ["value"], [{"value": "14"}])
        result = PipelineResult("report-3", self.directory, extracted, extracted, extracted, extracted, None, ())
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            adapt_pipeline_result(
                result,
                filename="report.jpg",
                uploaded_at=datetime.now(timezone.utc),
                pages_processed=1,
            )


if __name__ == "__main__":
    unittest.main()
