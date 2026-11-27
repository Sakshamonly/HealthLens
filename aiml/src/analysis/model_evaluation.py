
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

INPUT = Path("data/processed/training_dataset.csv")
OUTPUT = Path("data/processed/model_evaluation.csv")

df = pd.read_csv(INPUT)

required = {"PATIENT", "DESCRIPTION", "VALUE"}
if not required.issubset(df.columns):
    raise ValueError(f"Missing columns: {required - set(df.columns)}")

df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")
df = df.dropna(subset=["PATIENT", "DESCRIPTION", "VALUE"])

# Evaluate parameters with enough patient records.
parameters = df["DESCRIPTION"].value_counts()
parameters = parameters[parameters >= 50].index[:10]

all_results = []

for parameter in parameters:

    data = df[df["DESCRIPTION"] == parameter].copy()

    if data["PATIENT"].nunique() < 5:
        continue

    # Split by patient to prevent patient leakage.
    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.25,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(data, groups=data["PATIENT"])
    )

    train = data.iloc[train_idx]["VALUE"].values
    test = data.iloc[test_idx]["VALUE"].values

    if len(train) < 30 or len(test) < 10:
        continue

    # Fit on training population.
    model = IsolationForest(
        n_estimators=150,
        contamination=0.03,
        random_state=42
    )

    model.fit(train.reshape(-1, 1))

    # Untouched held-out observations.
    normal_values = test.copy()

    # Create clearly perturbed synthetic test anomalies.
    rng = np.random.default_rng(42)

    anomaly_values = np.concatenate([
        test * 3,
        test * 0.1
    ])

    anomaly_values = anomaly_values[
        np.isfinite(anomaly_values)
    ]

    if len(anomaly_values) == 0:
        continue

    X_test = np.concatenate([
        normal_values,
        anomaly_values
    ])

    y_true = np.concatenate([
        np.zeros(len(normal_values)),
        np.ones(len(anomaly_values))
    ])

    predictions = model.predict(X_test.reshape(-1, 1))
    y_pred = (predictions == -1).astype(int)

    all_results.append({
        "parameter": parameter,
        "train_records": len(train),
        "test_records": len(normal_values),
        "synthetic_anomalies": len(anomaly_values),
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "f1_score": f1_score(
            y_true, y_pred, zero_division=0
        )
    })

if not all_results:
    raise ValueError("Insufficient data for evaluation.")

results = pd.DataFrame(all_results)
results.to_csv(OUTPUT, index=False)

print("\n===== HEALTHLENS MODEL EVALUATION =====")
print(results.to_string(index=False))

print("\n===== MACRO AVERAGE =====")
print(
    results[["accuracy", "precision", "recall", "f1_score"]]
    .mean()
    .round(4)
)

print("\n===== CONFUSION MATRIX (LAST PARAMETER) =====")
print(confusion_matrix(y_true, y_pred))

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(
    y_true, y_pred,
    target_names=["Reference", "Synthetic anomaly"],
    zero_division=0
))

print("\nSaved:", OUTPUT)
print("\nNOTE: Metrics use synthetic injected anomalies.")
print("They are not clinical accuracy or real-world diagnostic performance.")
