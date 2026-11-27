from datetime import datetime
from app.schemas import ReportResponse
from app.services.aiml_bridge import OCRPage, run_pipeline
from app.services.pdf_service import prepare_pdf_pages
from app.services.report_store import StoredReport
from app.services.result_adapter import adapt_pipeline_result


def analyze_stored_report(record: StoredReport) -> ReportResponse:
    if record.file_path is None:
        raise ValueError("The uploaded file is no longer available for analysis.")

    work_dir = record.work_dir / "processing"
    work_dir.mkdir(parents=True, exist_ok=True)
    if record.file_type == "application/pdf":
        pages = prepare_pdf_pages(record.file_path, work_dir / "pages")
        page_count = len(pages)
    else:
        pages = [OCRPage(page_number=1, image_path=record.file_path)]
        page_count = 1

    result = run_pipeline(
        pages,
        work_dir / "results",
        record.report_id,
    )
    return adapt_pipeline_result(
        result,
        filename=record.filename,
        uploaded_at=record.uploaded_at,
        pages_processed=page_count,
    )
