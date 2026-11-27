from pathlib import Path
import tempfile
import unittest

import pymupdf
from PIL import Image

from app.utils.file_validation import InvalidUploadError, detect_and_validate_file


class FileValidationTests(unittest.TestCase):
    def test_detects_image_from_contents_not_extension(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "misleading.pdf"
            Image.new("RGB", (20, 20), "white").save(path, format="PNG")
            self.assertEqual(detect_and_validate_file(path), ("image/png", None))

    def test_rejects_encrypted_pdf(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "encrypted.pdf"
            document = pymupdf.open()
            document.new_page()
            document.save(path, encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="user")
            document.close()
            with self.assertRaisesRegex(InvalidUploadError, "Encrypted PDFs"):
                detect_and_validate_file(path)

    def test_rejects_corrupted_image(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "broken.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\nnot-an-image")
            with self.assertRaises(InvalidUploadError):
                detect_and_validate_file(path)


if __name__ == "__main__":
    unittest.main()
