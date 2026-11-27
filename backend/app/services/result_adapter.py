import csv
import math
from datetime import datetime
from pathlib import Path
import unicodedata

from app.schemas import LabParameter, Observation, ReportResponse
from app.services.aiml_bridge import PipelineResult


def _read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            headers = set(reader.fieldnames or [])
            missing = required - headers
            if missing:
                raise ValueError(
                    f"{path.name} is missing required columns: {', '.join(sorted(missing))}"
                )
            rows = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"{path.name} has an invalid row at line {line_number}")
                rows.append({key: value or "" for key, value in row.items()})
            return rows
    except OSError as error:
        raise ValueError(f"Unable to read pipeline output {path.name}") from error


def _number(value: str | None) -> float | None:
    if not value:
        return None
    try:
        result = float(value)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def _safe_title(filename: str) -> str:
    title = Path(filename).name
    title = "".join(
        character for character in title
        if not unicodedata.category(character).startswith("C")
    )
    return title[:150] or "Lab report"


def _status(flag: str) -> tuple[str, str]:
    mapping = {
        "WITHIN_REFERENCE": "Normal",
        "ABOVE_REFERENCE": "High",
        "BELOW_REFERENCE": "Low",
    }
    if flag in mapping:
        return mapping[flag], "report_reference_interval"
    return "Unavailable", "unavailable"


def _row_key(row: dict[str, str]) -> tuple[str, str, str]:
    return row.get("parameter", ""), row.get("value", ""), row.get("page_number", "")


def adapt_pipeline_result(
    result: PipelineResult,
    *,
    filename: str,
    uploaded_at: datetime,
    pages_processed: int,
) -> ReportResponse:
    extracted = _read_csv(
        result.extracted_csv, {"parameter", "value", "page_number"}
    )
    normalized = _read_csv(
        result.normalized_csv,
        {"parameter", "value", "normalized_value", "normalized_unit"},
    )
    clinical = _read_csv(
        result.clinical_csv, {"parameter", "clinical_flag"}
    )
    anomalies = (
        _read_csv(result.anomaly_csv, {"parameter", "status"})
        if result.anomaly_csv is not None
        else []
    )

    normalized_by_key: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    clinical_by_key: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    for row in normalized:
        normalized_by_key.setdefault(_row_key(row), []).append(row)
    for row in clinical:
        clinical_by_key.setdefault(_row_key(row), []).append(row)

    parameters = []
    for row in extracted:
        name = row["parameter"]
        key = _row_key(row)
        normalized_matches = normalized_by_key.get(key, [])
        clinical_matches = clinical_by_key.get(key, [])
        normalized_row = normalized_matches.pop(0) if normalized_matches else {}
        clinical_row = clinical_matches.pop(0) if clinical_matches else {}
        status, classification_source = _status(
            clinical_row.get("clinical_flag", "")
        )
        numeric_value = _number(normalized_row.get("normalized_value"))
        reference_low = _number(normalized_row.get("normalized_reference_low"))
        reference_high = _number(normalized_row.get("normalized_reference_high"))
        unit = normalized_row.get("normalized_unit") or None
        reference_range = None
        if (
            reference_low is not None
            and reference_high is not None
            and reference_low <= reference_high
        ):
            reference_range = (
                f"{reference_low:g}–{reference_high:g}"
                + (f" {unit}" if unit else "")
            )
        parameters.append(
            LabParameter(
                name=name,
                value=row["value"] or None,
                numeric_value=numeric_value,
                unit=unit,
                unit_source=(
                    "existing_configuration"
                    if normalized_row.get("normalized_unit")
                    else "unavailable"
                ),
                range=reference_range,
                status=status,
                range_source="report" if reference_range else "unavailable",
                classification_source=classification_source,
                source_page=_number(row["page_number"]),
            )
        )

    observations = []
    for row in anomalies:
        anomaly_result = row.get("anomaly_result") or row.get("result")
        if anomaly_result == "UNUSUAL":
            observations.append(
                Observation(
                    parameter=row["parameter"],
                    message=(
                        "The reference-data model marked this value as unusual. "
                        "This is informational and is not a clinical assessment."
                    ),
                    source="population_anomaly_model",
                )
            )

    warnings = list(result.warnings)
    review_flags = [
        "Report issuer and document authenticity could not be verified automatically."
    ]
    if not any(parameter.range for parameter in parameters):
        review_flags.append(
            "No report reference intervals were extracted; compare values with the original report."
        )
        warnings.append(
            "No report-provided reference intervals were detected; values are not classified as normal, high, or low."
        )
    warnings.append(
        "Units are assigned by the existing parameter configuration; units were not independently extracted from the report."
    )
    if not parameters:
        warnings.append("No supported parameters were present in the extraction output.")

    category = (
        "Complete Blood Count"
        if parameters
        else "Uncategorized laboratory report"
    )
    return ReportResponse(
        id=result.report_id,
        title=_safe_title(filename),
        category=category,
        date=uploaded_at,
        status="Analysed",
        parameters=parameters,
        observations=observations,
        warnings=warnings,
        review_flags=review_flags,
        history={},
        pages_processed=pages_processed,
    )
