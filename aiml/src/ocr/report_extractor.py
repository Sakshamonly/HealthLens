
import re
import os
import shutil
import pandas as pd
import pytesseract
import argparse

from PIL import Image, ImageEnhance, ImageOps
from pathlib import Path

configured_tesseract = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
if configured_tesseract:
    pytesseract.pytesseract.tesseract_cmd = configured_tesseract
elif Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe").exists():
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

REPORT = Path("data/uploads/second_report.jpg")
OUTPUT = Path("data/processed/ocr_extracted_results.csv")

PARAMETERS = {
    "Hemoglobin": ["haemoglobin", "hemoglobin"],
    "Total Leucocyte Count": ["total leucocyte count", "total leukocyte count"],
    "Neutrophils": ["neutrophil"],
    "Lymphocytes": ["lymphocyte"],
    "Eosinophils": ["eosinophil"],
    "Monocytes": ["monocyte"],
    "Basophils": ["basophil"],
    "RBC": ["red blood cell count"],
    "Hematocrit": ["hct"],
    "MCV": ["mcv"],
    "MCHC": ["mchc"],
    "MCH": ["mch"],
    "RDW": ["rdw-cv"],
    "Platelets": ["platelets counts", "platelet count"],
    "ESR": ["e.s.r", "esr"]
}

NUMBER_PATTERN = r"\d[\d,]*(?:\.\d+)?"
REFERENCE_UNIT_PATTERN = (
    r"(g\s*/\s*dL|g\s*/\s*L|mg\s*/\s*dL|"
    r"10\s*(?:\^?3|³)\s*/\s*(?:uL|µL)|"
    r"10\s*(?:\^?9|⁹)\s*/\s*L|"
    r"cells\s*/\s*(?:uL|µL|cmm)|lakh\s*/\s*cmm|"
    r"%|fL|pg|mm\s*/\s*hr)"
)
REFERENCE_INTERVAL_PATTERN = re.compile(
    rf"(?:reference|ref\.?|normal)\s*(?:range|interval)?\s*[:=]?\s*"
    rf"({NUMBER_PATTERN})\s*(?:-|–|—|\bto\b)\s*({NUMBER_PATTERN})"
    rf"(?:\s*({REFERENCE_UNIT_PATTERN}))?",
    re.IGNORECASE,
)


def extract_text(path):
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    image = ImageOps.autocontrast(ImageOps.grayscale(image))
    image = image.resize((image.width * 2, image.height * 2))
    image = ImageEnhance.Contrast(image).enhance(1.7)

    return pytesseract.image_to_string(image, config="--psm 6")


def extract_parameters(text, page_number=None):
    results = []

    for line in text.splitlines():
        normalized = line.lower().strip()

        for parameter, aliases in PARAMETERS.items():

            alias = next(
                (a for a in aliases if a in normalized), None
            )

            if not alias:
                continue

            position = normalized.find(alias)
            remaining = line[position + len(alias):]
            interval_match = REFERENCE_INTERVAL_PATTERN.search(remaining)
            value_matches = list(
                re.finditer(r"(?<![A-Za-z])" + NUMBER_PATTERN, remaining)
            )
            match = next(
                (
                    candidate
                    for candidate in value_matches
                    if interval_match is None
                    or not (
                        interval_match.start(1) <= candidate.start()
                        < interval_match.end(2)
                    )
                ),
                None,
            )
            reference_low = (
                float(interval_match.group(1).replace(",", ""))
                if interval_match
                else None
            )
            reference_high = (
                float(interval_match.group(2).replace(",", ""))
                if interval_match
                else None
            )
            reference_unit = (
                interval_match.group(3).strip()
                if interval_match and interval_match.group(3)
                else None
            )

            if not match:
                results.append({
                    "parameter": parameter,
                    "value": None,
                    "reference_low": reference_low,
                    "reference_high": reference_high,
                    "reference_unit": reference_unit,
                    "status": "MANUAL_REVIEW",
                    "source_text": line.strip(),
                    "page_number": page_number
                })
                break

            value = float(match.group().replace(",", ""))

            suspicious = (
                (parameter == "Hemoglobin" and value > 30) or
                (parameter == "Total Leucocyte Count" and value < 100) or
                (parameter == "Monocytes" and value > 10)
            )

            results.append({
                "parameter": parameter,
                "value": value,
                "reference_low": reference_low,
                "reference_high": reference_high,
                "reference_unit": reference_unit,
                "status": "MANUAL_REVIEW" if suspicious else "REVIEW_REQUIRED",
                "source_text": line.strip(),
                "page_number": page_number
            })
            break

    return results


def extract_report(input_path, output_path, page_number=None):
    input_path = Path(input_path)
    output_path = Path(output_path)
    text = extract_text(input_path)
    results = extract_parameters(text, page_number=page_number)
    columns = [
        "parameter",
        "value",
        "reference_low",
        "reference_high",
        "reference_unit",
        "status",
        "source_text",
        "page_number",
    ]
    df = pd.DataFrame(results, columns=columns)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=REPORT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    if not args.input.exists():
        parser.error(f"Report not found: {args.input}")

    df = extract_report(args.input, args.output)
    print("\n========== OCR EXTRACTION COMPLETE ==========")
    print(df.to_string(index=False))
    print("\nSaved:", args.output)


if __name__ == "__main__":
    main()
