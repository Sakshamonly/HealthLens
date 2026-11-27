import os
from pathlib import Path
import warnings

import pymupdf
from PIL import Image, UnidentifiedImageError


MAX_UPLOAD_BYTES = int(os.getenv("HEALTHLENS_MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))
MAX_PDF_PAGES = int(os.getenv("HEALTHLENS_MAX_PDF_PAGES", "20"))
MAX_IMAGE_PIXELS = 40_000_000


class InvalidUploadError(ValueError):
    pass


def detect_and_validate_file(path: Path) -> tuple[str, int | None]:
    size = path.stat().st_size
    if size == 0:
        raise InvalidUploadError("The uploaded file is empty.")
    if size > MAX_UPLOAD_BYTES:
        raise InvalidUploadError("The uploaded file exceeds the 10 MB limit.")

    with path.open("rb") as stream:
        signature = stream.read(8)

    if signature.startswith(b"%PDF-"):
        try:
            with pymupdf.open(path) as document:
                if document.needs_pass:
                    raise InvalidUploadError("Encrypted PDFs are not supported.")
                page_count = document.page_count
                if page_count < 1:
                    raise InvalidUploadError("The PDF contains no pages.")
                if page_count > MAX_PDF_PAGES:
                    raise InvalidUploadError(
                        f"PDFs may contain at most {MAX_PDF_PAGES} pages."
                    )
        except InvalidUploadError:
            raise
        except (pymupdf.FileDataError, RuntimeError, ValueError) as error:
            raise InvalidUploadError("The PDF file is damaged or unreadable.") from error
        return "application/pdf", page_count

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as image:
                image_format = image.format
                width, height = image.size
                if width * height > MAX_IMAGE_PIXELS:
                    raise InvalidUploadError("The image dimensions are too large.")
                image.verify()
    except InvalidUploadError:
        raise
    except (
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError,
        UnidentifiedImageError,
    ) as error:
        raise InvalidUploadError("The image file is damaged or unsupported.") from error

    detected_types = {"JPEG": "image/jpeg", "PNG": "image/png"}
    if image_format not in detected_types:
        raise InvalidUploadError("Use a JPG, PNG, or PDF report.")
    return detected_types[image_format], None
