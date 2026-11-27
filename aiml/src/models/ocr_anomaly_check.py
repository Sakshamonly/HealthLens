import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import IsolationForest

OCR_FILE = Path("data/processed/normalized_results.csv")
TRAIN_FILE = Path("data/processed/training_dataset.csv")
OUTPUT = Path("data/processed/ocr_health_analysis.csv")

# OCR parameter -> Synthea parameter mapping
PARAMETER_MAP = {
    "Hemoglobin": "Hemoglobin [Mass/volume] in Blood",
    "Total Leucocyte Count": "Leukocytes [#/volume] in Blood by Automated count",
    "Platelets": "Platelets [#/volume] in Blood by Automated count",
    "RBC": "Erythrocytes [#/volume] in Blood by Automated count"
}

UNIT_CONVERSION = {
    "Hemoglobin": 1,
    "Total Leucocyte Count": 0.001,
    "Platelets": 100,
    "RBC": 1
}

def analyze_ocr_results(ocr_path=OCR_FILE, training_path=TRAIN_FILE, output_path=OUTPUT):
    ocr = pd.read_csv(ocr_path)
    training = pd.read_csv(training_path, usecols=["DESCRIPTION", "VALUE"])

    ocr["normalized_value"] = pd.to_numeric(
        ocr["normalized_value"], errors="coerce"
    )

    training["VALUE"] = pd.to_numeric(
        training["VALUE"], errors="coerce"
    )

    results = []

    for _, row in ocr.iterrows():

        parameter = row["parameter"]
        value = row["normalized_value"]

        if parameter not in PARAMETER_MAP or pd.isna(value):
            results.append({
                "parameter": parameter,
                "value": value,
                "page_number": row.get("page_number"),
                "result": "NOT_SUPPORTED",
                "status": "MANUAL_REVIEW"
            })
            continue

        description = PARAMETER_MAP[parameter]

        reference = training[
            training["DESCRIPTION"] == description
        ]["VALUE"].dropna()

        if len(reference) < 30:
            results.append({
                "parameter": parameter,
                "value": value,
                "page_number": row.get("page_number"),
                "result": "INSUFFICIENT_REFERENCE_DATA",
                "status": "MANUAL_REVIEW"
            })
            continue

        converted_value = value * UNIT_CONVERSION[parameter]

        model = IsolationForest(
            n_estimators=150,
            contamination=0.03,
            random_state=42
        )

        model.fit(reference.to_numpy().reshape(-1, 1))

        prediction = model.predict([[converted_value]])

        score = model.decision_function([[converted_value]])[0]

        results.append({
            "parameter": parameter,
            "value": value,
            "page_number": row.get("page_number"),
            "reference_median": reference.median(),
            "anomaly_result": (
                "UNUSUAL" if prediction[0] == -1 else "WITHIN_MODEL_PATTERN"
            ),
            "anomaly_score": round(float(score), 5),
            "status": "REQUIRES_CLINICAL_REVIEW"
        })

    columns = [
        "parameter", "value", "page_number", "reference_median", "anomaly_result",
        "anomaly_score", "status", "result"
    ]
    output = pd.DataFrame(results, columns=columns)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)
    return output


def main():
    output = analyze_ocr_results()
    print("\n===== HEALTHLENS OCR + ML ANALYSIS =====")
    print(output.to_string(index=False))
    print("\nSaved:", OUTPUT)


if __name__ == "__main__":
    main()