
import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/normalized_results.csv")
OUTPUT = Path("data/processed/clinical_validation.csv")

def classify(row):
    value = pd.to_numeric(row["normalized_value"], errors="coerce")
    low = pd.to_numeric(row.get("normalized_reference_low"), errors="coerce")
    high = pd.to_numeric(row.get("normalized_reference_high"), errors="coerce")

    if pd.isna(value):
        return "MANUAL_REVIEW"

    if pd.isna(low) or pd.isna(high) or low > high:
        return "REFERENCE_NOT_AVAILABLE"

    if value < low:
        return "BELOW_REFERENCE"
    if value > high:
        return "ABOVE_REFERENCE"

    return "WITHIN_REFERENCE"


def validate_clinical(input_path=INPUT, output_path=OUTPUT):
    df = pd.read_csv(input_path)
    df["clinical_flag"] = df.apply(classify, axis=1)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    df = validate_clinical()
    print("\n===== CLINICAL VALIDATION =====")
    print(df[["parameter", "normalized_value", "normalized_unit", "clinical_flag"]].to_string(index=False))
    print("\nSaved:", OUTPUT)
