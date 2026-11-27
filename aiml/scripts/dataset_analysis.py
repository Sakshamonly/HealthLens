import pandas as pd
from pathlib import Path

DATA = Path("data/raw/synthea/observations.csv")
OUTPUT = Path("data/processed")

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)

# Keep laboratory observations only
lab = df[
    df["CATEGORY"].astype(str).str.lower() == "laboratory"
].copy()

# Convert values to numeric
lab["NUMERIC_VALUE"] = pd.to_numeric(
    lab["VALUE"], errors="coerce"
)

# Remove records without numeric values
lab = lab.dropna(subset=["NUMERIC_VALUE"])

# Parameter summary
summary = lab.groupby(
    ["DESCRIPTION", "UNITS"]
).agg(
    total_readings=("NUMERIC_VALUE", "count"),
    unique_patients=("PATIENT", "nunique")
).reset_index()

summary = summary.sort_values(
    "unique_patients", ascending=False
)

# Repeated readings
repeated = lab.groupby(
    ["PATIENT", "DESCRIPTION"]
).size().reset_index(name="readings")

repeated = repeated[repeated["readings"] > 1]

# Save outputs
lab.to_csv(OUTPUT / "laboratory_observations.csv", index=False)
summary.to_csv(OUTPUT / "lab_parameter_summary.csv", index=False)
repeated.to_csv(OUTPUT / "repeated_lab_readings.csv", index=False)

print("\n========== LAB ANALYSIS ==========")
print("Numeric lab records:", len(lab))
print("Unique lab parameters:", lab["DESCRIPTION"].nunique())
print("Patients:", lab["PATIENT"].nunique())
print("\nTOP 30 LAB PARAMETERS:")
print(summary.head(30).to_string(index=False))
print("\nRepeated patient-parameter pairs:", len(repeated))
print("\n3 CSV files saved in data/processed/")