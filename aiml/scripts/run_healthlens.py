
import argparse
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent

import sys

if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from src.analysis.trend_analysis import analyze_trends
from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="Run the HealthLens report pipeline.")
    parser.add_argument(
        "--input",
        type=Path,
        default=PROJECT / "data" / "uploads" / "second_report.jpg",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT / "data" / "processed",
    )
    parser.add_argument("--report-id", default="cli-report")
    args = parser.parse_args()

    print("\n========== HEALTHLENS PIPELINE ==========")
    result = run_pipeline(args.input, args.output_dir, args.report_id)
    print("OCR extraction, validation, normalization, clinical classification, and model comparison completed.")
    print("Patient-specific trend analysis is not available for a newly uploaded report.")

    training = PROJECT / "data" / "processed" / "training_dataset.csv"
    if training.is_file():
        analyze_trends(training, args.output_dir / "trend_analysis.csv")
        print("Dataset trend analysis completed separately.")

    print("\n========== PIPELINE COMPLETED ==========")
    print("Check", args.output_dir, "for generated CSV reports.")


if __name__ == "__main__":
    main()
