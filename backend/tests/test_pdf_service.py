from io import BytesIO
from pathlib import Path
import tempfile
import unittest

import pymupdf
from PIL import Image

from app.services.pdf_service import prepare_pdf_pages


class PDFServiceTests(unittest.TestCase):
    def test_extracts_text_and_renders_image_pages_in_order(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image_buffer = BytesIO()
            Image.new("RGB", (40, 40), "white").save(image_buffer, format="PNG")

            document = pymupdf.open()
            first = document.new_page()
            first.insert_text((72, 72), "Hemoglobin 13.2 g/dL")
            second = document.new_page()
            second.insert_image(second.rect, stream=image_buffer.getvalue())
            pdf_path = root / "multipage.pdf"
            document.save(pdf_path)
            document.close()

            pages = prepare_pdf_pages(pdf_path, root / "rendered")

            self.assertEqual([page.page_number for page in pages], [1, 2])
            self.assertIn("Hemoglobin", pages[0].text or "")
            self.assertIsNotNone(pages[1].image_path)
            self.assertTrue(pages[1].image_path.is_file())


if __name__ == "__main__":
    unittest.main()
