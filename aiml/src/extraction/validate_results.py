import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/ocr_extracted_results.csv")
OUTPUT = Path("data/processed/validated_results.csv")

rules = {
    "Hemoglobin": (3, 25),
    "Total Leucocyte Count": (100, 50000),
    "Neutrophils": (0, 100),
    "Lymphocytes": (0, 100),
    "Eosinophils": (0, 100),
    "Monocytes": (0, 100),
    "Basophils": (0, 100),
    "RBC": (1, 10),
    "Hematocrit": (5, 80),
    "MCV": (30, 150),
    "MCH": (5, 60),
    "MCHC": (10, 50),
    "RDW": (5, 40),
    "Platelets": (0.1, 20),
    "ESR": (0, 150)
}


def validate_results(input_path=INPUT, output_path=OUTPUT):
    df = pd.read_csv(input_path)
    df["status"] = "REQUIRES_USER_CONFIRMATION"

    for index, row in df.iterrows():
        parameter = row["parameter"]
        value = pd.to_numeric(row["value"], errors="coerce")

        if parameter not in rules or pd.isna(value):
            df.at[index, "status"] = "MANUAL_REVIEW"
            continue

        low, high = rules[parameter]
        df.at[index, "status"] = (
            "RANGE_CHECK_PASSED" if low <= value <= high else "MANUAL_REVIEW"
        )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    result = validate_results()
    print("\nVALIDATION COMPLETE")
    print(result[["parameter", "value", "status"]].to_string(index=False))
    print("\nSaved:", OUTPUT)