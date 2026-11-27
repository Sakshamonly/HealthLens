from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis.clinical_validation import validate_clinical
from src.extraction.normalize_results import normalize_results
from src.extraction.validate_results import validate_results
from src.models.ocr_anomaly_check import analyze_ocr_results
from src.ocr.report_extractor import extract_parameters, extract_text

DEFAULT_TRAINING_DATASET = PROJECT_ROOT / "data" / "processed" / "training_dataset.csv"


@dataclass(frozen=True)
class OCRPage:
    page_number: int
    image_path: Path | None = None
    text: str | None = None


@dataclass(frozen=True)
class PipelineResult:
    report_id: str
    output_dir: Path
    extracted_csv: Path
    validated_csv: Path
    normalized_csv: Path
    clinical_csv: Path
    anomaly_csv: Path | None
    warnings: tuple[str, ...]


def run_pipeline(
    input_path: str | Path | Sequence[OCRPage],
    output_dir: str | Path,
    report_id: str,
    *,
    training_dataset_path: str | Path | None = None,
) -> PipelineResult:
    """Run supported per-report stages without writing to shared artifacts."""
    if not report_id.strip():
        raise ValueError("report_id must not be empty")

    destination = Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    training_path = Path(training_dataset_path or DEFAULT_TRAINING_DATASET).resolve()

    if isinstance(input_path, (str, Path)):
        source = Path(input_path).resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Report image does not exist: {source}")
        if source.suffix.lower() == ".pdf":
            raise ValueError("PDF inputs must be preprocessed into OCRPage items first")
        pages = [OCRPage(page_number=1, image_path=source)]
    else:
        pages = list(input_path)

    if not pages:
        raise ValueError("At least one page is required")

    rows = []
    seen = set()
    for page in pages:
        if page.image_path is None and page.text is None:
            raise ValueError(f"Page {page.page_number} has no readable content")
        page_results = []
        if page.text is not None:
            page_results.extend(extract_parameters(page.text, page.page_number))
        if page.image_path is not None:
            page_results.extend(
                extract_parameters(extract_text(page.image_path), page.page_number)
            )
        for result in page_results:
            key = (result["parameter"], result["value"], page.page_number)
            if key not in seen:
                seen.add(key)
                result["report_id"] = report_id
                rows.append(result)

    if not rows:
        raise ValueError("No supported laboratory parameters were extracted")

    extracted_csv = destination / "ocr_extracted_results.csv"
    pd.DataFrame(rows).to_csv(extracted_csv, index=False)
    validated_csv = destination / "validated_results.csv"
    normalized_csv = destination / "normalized_results.csv"
    clinical_csv = destination / "clinical_validation.csv"
    validate_results(extracted_csv, validated_csv)
    normalize_results(validated_csv, normalized_csv)
    validate_clinical(normalized_csv, clinical_csv)

    anomaly_csv = None
    warnings = [
        "Document issuer and authenticity are not verified by this analysis."
    ]
    if training_path.is_file():
        anomaly_csv = destination / "ocr_health_analysis.csv"
        analyze_ocr_results(normalized_csv, training_path, anomaly_csv)
        warnings.append(
            "The anomaly comparison uses a reference dataset and is informational, not a clinical assessment."
        )
    else:
        warnings.append("Model comparison was skipped because the reference dataset is unavailable.")

    return PipelineResult(
        report_id=report_id,
        output_dir=destination,
        extracted_csv=extracted_csv,
        validated_csv=validated_csv,
        normalized_csv=normalized_csv,
        clinical_csv=clinical_csv,
        anomaly_csv=anomaly_csv,
        warnings=tuple(warnings),
    )
