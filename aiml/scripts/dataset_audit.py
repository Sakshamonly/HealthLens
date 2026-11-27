import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/synthea")

patients = pd.read_csv(DATA_DIR / "patients.csv")
observations = pd.read_csv(DATA_DIR / "observations.csv")

print("\n========== HEALTHLENS DATASET AUDIT ==========")

print("\nPATIENTS")
print("Total patients:", len(patients))
print("Columns:", patients.columns.tolist())

print("\nOBSERVATIONS")
print("Total observations:", len(observations))
print("Columns:", observations.columns.tolist())

print("\nMISSING VALUES")
print(observations.isnull().sum())

print("\nTOP 20 OBSERVATION TYPES")
description_col = next(
    (c for c in observations.columns if c.lower() == "description"),
    None
)

if description_col:
    print(observations[description_col].value_counts().head(20))
else:
    print("Description column not found.")

print("\nDATE RANGE")
date_col = next(
    (c for c in observations.columns if c.lower() == "date"),
    None
)

if date_col:
    dates = pd.to_datetime(observations[date_col], errors="coerce")
    print("Start:", dates.min())
    print("End:", dates.max())
else:
    print("Date column not found.")

print("\nREPEATED PATIENT OBSERVATIONS")
patient_col = next(
    (c for c in observations.columns if c.lower() == "patient"),
    None
)

if patient_col and description_col:
    repeated = observations.groupby(
        [patient_col, description_col]
    ).size()

    print("Patient-parameter combinations with repeated readings:",
          (repeated > 1).sum())
else:
    print("Required columns not found.")

print("\n========== AUDIT COMPLETE ==========")