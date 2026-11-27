from pathlib import Path
import re

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.schemas import ReportResponse, ReportSummary, TrendPoint, UploadResponse
from app.services.auth import require_user
from app.services.pipeline import analyze_stored_report
from app.services.report_store import ReportStore, StoredReport
from app.utils.file_validation import (
    MAX_UPLOAD_BYTES,
    InvalidUploadError,
    detect_and_validate_file,
)

router = APIRouter(prefix="/api/reports", tags=["reports"])


def _store(request: Request) -> ReportStore:
    return request.app.state.report_store


def _summary(record: StoredReport) -> ReportSummary:
    parameters = record.result.parameters if record.result else []
    return ReportSummary(
        id=record.report_id,
        title=record.result.title if record.result else record.filename,
        category=record.result.category if record.result else "Pending analysis",
        date=record.uploaded_at,
        status=record.status,
        parameter_count=len(parameters),
        attention=sum(parameter.status in ("High", "Low") for parameter in parameters),
    )


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_report(
    request: Request,
    file: UploadFile = File(...),
    consent: bool = Form(...),
    user_id: str = Depends(require_user),
):
    if not consent:
        await file.close()
        raise HTTPException(
            status_code=400,
            detail="Confirm the report processing and account storage notice before uploading.",
        )
    store = _store(request)
    filename = Path(file.filename or "lab-report").name
    record, file_path = store.register(
        user_id,
        filename,
        "application/octet-stream",
        0,
        ".upload",
        consent_version="privacy-v1",
    )
    size = 0
    valid_upload = False
    try:
        with file_path.open("wb") as destination:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    limit_mb = MAX_UPLOAD_BYTES / (1024 * 1024)
                    raise InvalidUploadError(
                        f"The uploaded file exceeds the {limit_mb:g} MB limit."
                    )
                destination.write(chunk)
        file_type = detect_and_validate_file(file_path)[0]
        valid_upload = True
    except InvalidUploadError as error:
        raise HTTPException(status_code=415, detail=str(error)) from error
    except OSError as error:
        raise HTTPException(status_code=400, detail="Unable to store the uploaded file.") from error
    finally:
        await file.close()
        if not valid_upload:
            store.close_report(record)

    suffix = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "application/pdf": ".pdf",
    }[file_type]
    detected_path = record.work_dir / f"upload{suffix}"
    file_path.replace(detected_path)
    record.file_path = detected_path
    record.file_type = file_type
    record.file_size = size
    store.save_result(record)
    return UploadResponse(
        report_id=record.report_id,
        filename=filename,
        file_type=file_type,
        file_size=size,
        uploaded_at=record.uploaded_at,
        status="Pending",
    )


@router.post("/{report_id}/analyze", response_model=ReportResponse)
async def analyze_report(
    report_id: str,
    request: Request,
    user_id: str = Depends(require_user),
):
    if not re.fullmatch(r"[a-f0-9]{32}", report_id):
        raise HTTPException(status_code=404, detail="Report not found.")
    store = _store(request)
    record = store.get(report_id, user_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    lock = store.locks.get(report_id)
    if lock is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    async with lock:
        if store.get(report_id, user_id) is not record:
            raise HTTPException(status_code=404, detail="Report not found.")
        if record.result is not None:
            return record.result
        if record.file_path is None:
            raise HTTPException(status_code=409, detail="Uploaded file is no longer available.")
        record.status = "Processing"
        store.save_result(record)
        try:
            result = await run_in_threadpool(analyze_stored_report, record)
        except (ValueError, OSError, RuntimeError) as error:
            record.status = "Failed"
            store.clear_processing(record)
            store.save_result(record)
            raise HTTPException(status_code=422, detail=str(error)) from error
        history: dict[str, list[TrendPoint]] = {}
        for previous in store.all(user_id):
            if previous.report_id == record.report_id or previous.result is None:
                continue
            for parameter in previous.result.parameters:
                if parameter.numeric_value is None:
                    continue
                history.setdefault(parameter.name, []).append(
                    TrendPoint(
                        date=previous.uploaded_at.date().isoformat(),
                        value=parameter.numeric_value,
                    )
                )
        for parameter in result.parameters:
            if parameter.numeric_value is not None:
                history.setdefault(parameter.name, []).append(
                    TrendPoint(
                        date=record.uploaded_at.date().isoformat(),
                        value=parameter.numeric_value,
                    )
                )
        for points in history.values():
            points.sort(key=lambda point: point.date)
        result = result.model_copy(update={"history": history})
        record.result = result
        record.status = "Analysed"
        store.save_result(record)
        store.release_source(record)
        return result


@router.get("", response_model=list[ReportSummary])
def list_reports(request: Request, user_id: str = Depends(require_user)):
    return [_summary(record) for record in _store(request).all(user_id)]


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: str,
    request: Request,
    user_id: str = Depends(require_user),
):
    if not re.fullmatch(r"[a-f0-9]{32}", report_id):
        raise HTTPException(status_code=404, detail="Report not found.")
    record = _store(request).get(report_id, user_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    if record.result is not None:
        return record.result
    raise HTTPException(status_code=409, detail="Report analysis is not complete.")


@router.delete("/{report_id}", status_code=204)
async def delete_report(
    report_id: str,
    request: Request,
    user_id: str = Depends(require_user),
):
    if not re.fullmatch(r"[a-f0-9]{32}", report_id):
        raise HTTPException(status_code=404, detail="Report not found.")
    store = _store(request)
    record = store.get(report_id, user_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    lock = store.locks.get(report_id)
    if lock is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    async with lock:
        if store.get(report_id, user_id) is not record:
            raise HTTPException(status_code=404, detail="Report not found.")
        deleted = store.delete_report(report_id, user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Report not found.")
    return Response(status_code=204)
