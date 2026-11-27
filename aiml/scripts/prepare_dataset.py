import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/laboratory_observations.csv")
OUTPUT = Path("data/processed")

df = pd.read_csv(INPUT)

selected = [
    "Hemoglobin [Mass/volume] in Blood",
    "Platelets [#/volume] in Blood by Automated count",
    "Leukocytes [#/volume] in Blood by Automated count",
    "Glucose",
    "Creatinine",
    "Urea Nitrogen",
    "Low Density Lipoprotein Cholesterol",
    "High Density Lipoprotein Cholesterol",
    "Total Cholesterol",
    "Triglycerides",
    "Hemoglobin A1c/Hemoglobin.total in Blood"
]

df = df[df["DESCRIPTION"].isin(selected)].copy()

df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")

df = df.dropna(subset=["PATIENT", "DATE", "VALUE"])

df = df.sort_values(["PATIENT", "DESCRIPTION", "DATE"])

df.to_csv(OUTPUT / "training_dataset.csv", index=False)

print("TRAINING DATASET READY")
print("Total records:", len(df))
print("Patients:", df["PATIENT"].nunique())
print("\nParameters:")
print(df["DESCRIPTION"].value_counts())
print("\nSaved: data/processed/training_dataset.csv")