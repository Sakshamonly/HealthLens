from pathlib import Path
import tempfile
import unittest

from app.services.aiml_bridge import OCRPage, run_pipeline


class PipelineIsolationTests(unittest.TestCase):
    def test_supplied_image_path_is_used_and_outputs_are_isolated(self):
        from PIL import Image, ImageDraw, ImageFont

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            font_path = Path(r"C:\Windows\Fonts\arial.ttf")
            font = ImageFont.truetype(str(font_path), 48) if font_path.exists() else ImageFont.load_default()
            image_path = root / "user-selected-image.png"
            image = Image.new("RGB", (1200, 180), "white")
            ImageDraw.Draw(image).text((40, 45), "Hemoglobin 13.2 g/dL", fill="black", font=font)
            image.save(image_path)

            first = run_pipeline(
                image_path,
                root / "report-one",
                "report-one",
                training_dataset_path=root / "missing-training.csv",
            )
            second = run_pipeline(
                [OCRPage(page_number=2, text="Hemoglobin 14.1 g/dL")],
                root / "report-two",
                "report-two",
                training_dataset_path=root / "missing-training.csv",
            )

            self.assertTrue(first.extracted_csv.is_file())
            self.assertTrue(second.extracted_csv.is_file())
            self.assertNotEqual(first.output_dir, second.output_dir)
            self.assertIn("report_id", first.extracted_csv.read_text(encoding="utf-8"))
            self.assertIn("Hemoglobin", first.extracted_csv.read_text(encoding="utf-8"))
            self.assertTrue(any("reference dataset is unavailable" in item for item in first.warnings))
            self.assertTrue(any("authenticity" in item.lower() for item in second.warnings))


if __name__ == "__main__":
    unittest.main()
