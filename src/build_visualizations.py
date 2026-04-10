from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


COLOR_MAP = {
    "No reported somatic comorbidity": "#a0aec0",
    "Cardiovascular": "#2b6cb0",
    "Neurological": "#e53e3e",
    "Musculoskeletal": "#ed8936",
    "Gastrointestinal": "#ecc94b",
    "Endocrine": "#9f7aea",
    "Genitourinary": "#4fd1c5",
    "Respiratory": "#63b3ed",
    "Ophthalmology / ENT": "#f687b3",
    "Other": "#718096",
}

FRIENDLY_CODE_NAMES = {
    "I10": "Hypertension (I10)",
    "I11": "Hypertensive heart disease (I11)",
    "I67": "Cerebrovascular disease (I67)",
    "E66": "Obesity (E66)",
    "G90": "Autonomic dysfunction (G90)",
    "G93": "Other brain disorders (G93)",
    "K29": "Gastritis / duodenitis (K29)",
    "K58": "IBS (K58)",
    "M42": "Osteochondrosis (M42)",
    "N60": "Benign mammary dysplasia (N60)",
    "H35": "Retinal disorders (H35)",
    "H52": "Refraction / accommodation disorders (H52)",
    "J45": "Asthma (J45)",
}


def build_visualizations(input_path: Path, output_dir: Path) -> None:
    sns.set_style("whitegrid")
    plt.rcParams["figure.figsize"] = (11, 8)

    df = pd.read_csv(input_path)
    without_z00 = df[df["category_name"] != "No reported somatic comorbidity"].copy()

    output_dir.mkdir(parents=True, exist_ok=True)

    category_counts = (
        without_z00.groupby("category_name", as_index=False)["count"]
        .sum()
        .sort_values(by="count", ascending=False)
    )
    colors = [COLOR_MAP.get(cat, "#333333") for cat in category_counts["category_name"]]

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.pie(
        category_counts["count"],
        labels=category_counts["category_name"],
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
        explode=[0.05] + [0] * max(len(category_counts) - 1, 0),
        shadow=False,
        textprops={"fontsize": 10},
    )
    ax.set_title("Somatic comorbidity structure", fontsize=15, pad=20)
    plt.tight_layout()
    fig.savefig(output_dir / "somatic_comorbidity_pie.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    top_codes = (
        without_z00.groupby("somatic_code", as_index=False)["count"]
        .sum()
        .sort_values(by="count", ascending=False)
        .head(10)
    )
    top_codes["label"] = top_codes["somatic_code"].map(FRIENDLY_CODE_NAMES).fillna(
        top_codes["somatic_code"]
    )

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(
        data=top_codes,
        x="count",
        y="label",
        hue="label",
        palette="viridis",
        dodge=False,
        legend=False,
        ax=ax,
    )
    ax.set_title("Top somatic comorbidity codes", fontsize=15)
    ax.set_xlabel("Count")
    ax.set_ylabel("")
    plt.tight_layout()
    fig.savefig(output_dir / "top_somatic_codes.png", dpi=300)
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create charts from the processed comorbidity matrix."
    )
    parser.add_argument("--input", required=True, help="Path to processed matrix CSV.")
    parser.add_argument(
        "--output-dir", required=True, help="Directory where images will be saved."
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_visualizations(Path(args.input), Path(args.output_dir))
    print(f"Charts saved to {args.output_dir}")


if __name__ == "__main__":
    main()
