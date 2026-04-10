from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def build_excel_report(input_path: Path, output_path: Path) -> None:
    df = pd.read_csv(input_path)

    sorted_df = df.sort_values(by=["main_psych_code", "count"], ascending=[True, False])

    category_pivot = df.pivot_table(
        index="main_psych_code",
        columns="category_name",
        values="count",
        aggfunc="sum",
        fill_value=0,
    )
    category_pivot["total_count"] = category_pivot.sum(axis=1)
    category_pivot = category_pivot.sort_values(by="total_count", ascending=False)

    top_codes = (
        df[df["category_name"] != "No reported somatic comorbidity"]
        .groupby("somatic_code")["count"]
        .sum()
        .nlargest(15)
        .index
    )
    top_codes_df = df[
        (df["somatic_code"].isin(top_codes))
        | (df["category_name"] == "No reported somatic comorbidity")
    ]
    code_pivot = top_codes_df.pivot_table(
        index="main_psych_code",
        columns="somatic_code",
        values="count",
        aggfunc="sum",
        fill_value=0,
    )

    if "Z00" in code_pivot.columns:
        ordered_columns = ["Z00"] + [col for col in code_pivot.columns if col != "Z00"]
        code_pivot = code_pivot[ordered_columns]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        category_pivot.to_excel(writer, sheet_name="summary_by_category")
        code_pivot.to_excel(writer, sheet_name="top_codes")
        sorted_df.to_excel(writer, sheet_name="aggregated_rows", index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate an Excel report from the comorbidity matrix."
    )
    parser.add_argument("--input", required=True, help="Path to processed matrix CSV.")
    parser.add_argument("--output", required=True, help="Path to Excel workbook.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_excel_report(Path(args.input), Path(args.output))
    print(f"Excel report saved to {args.output}")


if __name__ == "__main__":
    main()
