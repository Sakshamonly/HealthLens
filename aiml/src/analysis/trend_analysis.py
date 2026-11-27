import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/training_dataset.csv")
OUTPUT = Path("data/processed/trend_analysis.csv")


def analyze_trends(input_path=INPUT, output_path=OUTPUT):
    df = pd.read_csv(input_path)
    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")
    df = df.dropna(subset=["PATIENT", "DATE", "VALUE"])
    df = df.sort_values(["PATIENT", "DESCRIPTION", "DATE"])

    df["PREVIOUS_VALUE"] = df.groupby(
        ["PATIENT", "DESCRIPTION"]
    )["VALUE"].shift(1)
    df["VALUE_CHANGE"] = df["VALUE"] - df["PREVIOUS_VALUE"]
    df["PERCENT_CHANGE"] = (
        df["VALUE_CHANGE"]
        / df["PREVIOUS_VALUE"].abs().replace(0, float("nan"))
    ) * 100
    df["TREND"] = "FIRST_READING"
    df.loc[df["VALUE_CHANGE"] > 0, "TREND"] = "INCREASING"
    df.loc[df["VALUE_CHANGE"] < 0, "TREND"] = "DECREASING"
    df.loc[df["VALUE_CHANGE"] == 0, "TREND"] = "STABLE"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    df = analyze_trends()
    print("\n========== HEALTHLENS TREND ANALYSIS ==========")
    print("Total records:", len(df))
    print("Patients:", df["PATIENT"].nunique())
    print("Parameters:", df["DESCRIPTION"].nunique())
    print("\nTREND DISTRIBUTION:")
    print(df["TREND"].value_counts())
    print("\nSAMPLE RESULTS:")
    print(df[[
        "PATIENT", "DATE", "DESCRIPTION",
        "VALUE", "PREVIOUS_VALUE", "PERCENT_CHANGE", "TREND"
    ]].tail(15).to_string(index=False))
    print("\nSaved:", OUTPUT)
