import pandas as pd

df = pd.read_csv("data/processed/laboratory_observations.csv")

df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")

summary = df.groupby("DESCRIPTION").agg(
    total_readings=("PATIENT", "count"),
    patients=("PATIENT", "nunique"),
    first_date=("DATE", "min"),
    last_date=("DATE", "max")
).reset_index()

summary["avg_readings_per_patient"] = (
    summary["total_readings"] / summary["patients"]
)

summary = summary.sort_values(
    "patients", ascending=False
)

print("\n===== REPEATED LAB DATA CHECK =====")
print(summary.head(30).to_string(index=False))

summary.to_csv(
    "data/processed/parameter_coverage.csv",
    index=False
)

print("\nSaved: data/processed/parameter_coverage.csv")