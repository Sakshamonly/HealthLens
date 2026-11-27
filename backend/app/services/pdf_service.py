from pathlib import Path

import pymupdf

from app.services.aiml_bridge import OCRPage


def prepare_pdf_pages(pdf_path: Path, page_output_dir: Path) -> list[OCRPage]:
    page_output_dir.mkdir(parents=True, exist_ok=True)
    pages: list[OCRPage] = []
    with pymupdf.open(pdf_path) as document:
        if document.needs_pass:
            raise ValueError("Encrypted PDFs are not supported.")
        for index, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            image_path = None
            if not text or page.get_images(full=True):
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), alpha=False)
                image_path = page_output_dir / f"page-{index:03d}.png"
                pixmap.save(image_path)
            pages.append(
                OCRPage(
                    page_number=index,
                    image_path=image_path,
                    text=text or None,
                )
            )
    return pages
