
import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/validated_results.csv")
OUTPUT = Path("data/processed/normalized_results.csv")

# Units assigned from known report parameter definitions
UNIT_MAP = {
    "Hemoglobin": "g/dL",
    "Total Leucocyte Count": "/cmm",
    "Neutrophils": "%",
    "Lymphocytes": "%",
    "Eosinophils": "%",
    "Monocytes": "%",
    "Basophils": "%",
    "RBC": "millions/cumm",
    "Hematocrit": "%",
    "MCV": "cubic micron",
    "MCH": "pg",
    "MCHC": "g/dL",
    "RDW": "%",
    "Platelets": "Lakh/cmm",
    "ESR": "mm/hr"
}


def normalize_results(input_path=INPUT, output_path=OUTPUT):
    df = pd.read_csv(input_path)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["normalized_value"] = df["value"]
    df["unit"] = df["parameter"].map(UNIT_MAP)
    df["normalized_unit"] = df["unit"]
    for column in ("reference_low", "reference_high"):
        if column not in df:
            df[column] = pd.NA
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["normalized_reference_low"] = df["reference_low"]
    df["normalized_reference_high"] = df["reference_high"]

    mask = df["parameter"] == "Total Leucocyte Count"
    scaled_values = mask & (df["value"].abs() >= 100)
    df.loc[scaled_values, "normalized_value"] = (
        df.loc[scaled_values, "value"] / 1000
    )
    for column in ("reference_low", "reference_high"):
        scaled = mask & df[column].notna() & (df[column].abs() >= 100)
        df.loc[scaled, f"normalized_{column}"] = df.loc[scaled, column] / 1000
    df.loc[mask, "normalized_unit"] = "10^3/uL"

    mask = df["parameter"] == "Platelets"
    scaled_values = mask & (df["value"].abs() < 20)
    df.loc[scaled_values, "normalized_value"] = (
        df.loc[scaled_values, "value"] * 100
    )
    for column in ("reference_low", "reference_high"):
        scaled = mask & df[column].notna() & (df[column].abs() < 20)
        df.loc[scaled, f"normalized_{column}"] = df.loc[scaled, column] * 100
    df.loc[mask, "normalized_unit"] = "10^3/uL"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    df = normalize_results()
    print("\n========== UNIT NORMALIZATION ==========")
    print(df[[
        "parameter", "value", "unit",
        "normalized_value", "normalized_unit"
    ]].to_string(index=False))
    print("\nSaved:", OUTPUT)
