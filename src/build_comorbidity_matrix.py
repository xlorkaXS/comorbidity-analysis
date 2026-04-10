from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


CATEGORY_MAP = {
    "I": "Cardiovascular",
    "G": "Neurological",
    "K": "Gastrointestinal",
    "E": "Endocrine",
    "M": "Musculoskeletal",
    "J": "Respiratory",
    "N": "Genitourinary",
    "H": "Ophthalmology / ENT",
    "Z": "No reported somatic comorbidity",
}

LOOKALIKE_CYRILLIC_MAP = {
    "А": "A",
    "В": "B",
    "Е": "E",
    "К": "K",
    "М": "M",
    "Н": "H",
    "О": "O",
    "Р": "P",
    "С": "C",
    "Т": "T",
    "Х": "X",
    "У": "Y",
}

REQUIRED_COLUMNS = {"main_text", "main_text_out", "comorbid_text"}


def normalize_text(text: object) -> str:
    if not isinstance(text, str):
        return ""

    normalized = text.upper()
    for cyrillic, latin in LOOKALIKE_CYRILLIC_MAP.items():
        normalized = normalized.replace(cyrillic, latin)
    return normalized


def extract_main_psych_code(text: str) -> str | None:
    normalized = normalize_text(text)
    match = re.search(r"\b(F)[\s._-]*(\d{2}(?:\.\d{1,3})?)", normalized)
    if not match:
        return None
    return match.group(1) + match.group(2)


def extract_somatic_codes(text: str) -> list[str]:
    normalized = normalize_text(text)
    matches = re.findall(r"\b([A-EG-Z])[\s._-]*(\d{2})", normalized)
    return sorted({letter + digits for letter, digits in matches})


def build_matrix(input_path: Path, output_path: Path) -> pd.DataFrame:
    df = pd.read_csv(input_path, dtype=str, on_bad_lines="skip")
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    pairs: list[dict[str, object]] = []
    for _, row in df.iterrows():
        main_text = f"{row.get('main_text', '')} {row.get('main_text_out', '')}"
        comorbid_text = str(row.get("comorbid_text", ""))

        main_psych_code = extract_main_psych_code(main_text)
        if not main_psych_code:
            continue

        somatic_codes = extract_somatic_codes(comorbid_text)
        if not somatic_codes:
            pairs.append(
                {
                    "main_psych_code": main_psych_code,
                    "somatic_code": "Z00",
                    "somatic_category": "Z",
                }
            )
            continue

        for somatic_code in somatic_codes:
            pairs.append(
                {
                    "main_psych_code": main_psych_code,
                    "somatic_code": somatic_code,
                    "somatic_category": somatic_code[0],
                }
            )

    result_df = pd.DataFrame(pairs)
    if result_df.empty:
        raise ValueError("No ICD-10 pairs were extracted from the input file.")

    result_df["category_name"] = (
        result_df["somatic_category"].map(CATEGORY_MAP).fillna("Other")
    )

    final_df = (
        result_df.groupby(
            ["main_psych_code", "category_name", "somatic_code"], dropna=False
        )
        .size()
        .reset_index(name="count")
        .sort_values(by=["main_psych_code", "count"], ascending=[True, False])
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_csv(output_path, index=False)
    return final_df


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a comorbidity matrix from raw diagnosis text."
    )
    parser.add_argument("--input", required=True, help="Path to raw CSV input.")
    parser.add_argument("--output", required=True, help="Path to output CSV.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_df = build_matrix(Path(args.input), Path(args.output))
    print(
        "Done. "
        f"Generated {len(output_df)} aggregated rows "
        f"from {output_df['main_psych_code'].nunique()} psychiatric codes."
    )


if __name__ == "__main__":
    main()
