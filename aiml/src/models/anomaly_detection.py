import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

INPUT = Path("data/processed/training_dataset.csv")
OUTPUT = Path("data/processed/anomaly_results.csv")

df = pd.read_csv(INPUT)

df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")
df = df.dropna(subset=["VALUE", "DESCRIPTION", "PATIENT"])

results = []

# Train a separate model for each parameter and unit
for (parameter, unit), group in df.groupby(
    ["DESCRIPTION", "UNITS"], dropna=False
):
    if len(group) < 30:
        continue

    model = IsolationForest(
        n_estimators=100,
        contamination=0.03,
        random_state=42
    )

    values = group[["VALUE"]]
    predictions = model.fit_predict(values)

    group = group.copy()
    group["ANOMALY"] = predictions == -1
    group["ANOMALY_SCORE"] = -model.decision_function(values)

    results.append(group)

if results:
    final = pd.concat(results, ignore_index=True)
    final.to_csv(OUTPUT, index=False)

    print("\n===== HEALTHLENS ANOMALY RESULTS =====")
    print("Total records:", len(final))
    print("Anomalies detected:", final["ANOMALY"].sum())
    print("Normal records:", (~final["ANOMALY"]).sum())

    print("\nANOMALIES BY PARAMETER:")
    print(
        final[final["ANOMALY"]]
        .groupby("DESCRIPTION")
        .size()
        .sort_values(ascending=False)
    )

    print("\nSaved:", OUTPUT)
else:
    print("No suitable parameter groups found.")