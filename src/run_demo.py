from __future__ import annotations

from pathlib import Path

from build_comorbidity_matrix import build_matrix
from build_excel_report import build_excel_report
from build_visualizations import build_visualizations


ROOT = Path(__file__).resolve().parent.parent
RAW_INPUT = ROOT / "data" / "raw" / "sample_diagnoses.csv"
MATRIX_OUTPUT = ROOT / "data" / "processed" / "comorbidity_matrix.csv"
EXCEL_OUTPUT = ROOT / "reports" / "comorbidity_report.xlsx"
REPORTS_DIR = ROOT / "reports"


def main() -> None:
    build_matrix(RAW_INPUT, MATRIX_OUTPUT)
    build_excel_report(MATRIX_OUTPUT, EXCEL_OUTPUT)
    build_visualizations(MATRIX_OUTPUT, REPORTS_DIR)
    print("Demo pipeline completed successfully.")
    print(f"Processed matrix: {MATRIX_OUTPUT}")
    print(f"Excel report: {EXCEL_OUTPUT}")
    print(f"Charts directory: {REPORTS_DIR}")


if __name__ == "__main__":
    main()
