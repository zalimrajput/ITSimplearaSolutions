from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .chart_assets import CHARTS, OBSOLETE_CHART_FILES


BACKEND_DIR = Path(__file__).resolve().parent
DATA_PATH = BACKEND_DIR / "data" / "Steel_industry_data.csv"
CHARTS_DIR = BACKEND_DIR / "static" / "charts"

REQUIRED_COLUMNS = {
    "date",
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
    "WeekStatus",
    "Day_of_week",
    "Load_Type",
}
MEASURED_NUMERIC_COLUMNS = [
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
]
CORRELATION_COLUMNS = [
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
    "Hour",
    "Month",
    "Is_Weekend",
]
CORRELATION_LABELS = [
    "Usage\n(kWh)",
    "Lagging\nreactive",
    "Leading\nreactive",
    "CO₂",
    "Lagging\nPF",
    "Leading\nPF",
    "Seconds\nfrom midnight",
    "Hour",
    "Month",
    "Weekend",
]

def load_energy_dataset(dataset_path: Path = DATA_PATH) -> pd.DataFrame:
    data = pd.read_csv(dataset_path)
    missing_columns = REQUIRED_COLUMNS - set(data.columns)
    if missing_columns:
        raise ValueError(
            f"{dataset_path} is missing required columns: {sorted(missing_columns)}"
        )
    if data.empty:
        raise ValueError(f"{dataset_path} contains no data rows.")

    data = data.copy()
    data["date"] = pd.to_datetime(
        data["date"], format="%d/%m/%Y %H:%M", errors="coerce"
    )
    if data["date"].isna().any():
        invalid_count = int(data["date"].isna().sum())
        raise ValueError(f"{dataset_path} contains {invalid_count} invalid timestamps.")

    for column in MEASURED_NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    numeric_values = data[MEASURED_NUMERIC_COLUMNS].to_numpy(dtype=float)
    if not np.isfinite(numeric_values).all():
        raise ValueError(
            f"{dataset_path} contains missing or non-finite numeric measurements."
        )

    for column in ("WeekStatus", "Day_of_week", "Load_Type"):
        if data[column].isna().any():
            raise ValueError(f"{dataset_path} contains missing values in {column}.")

    unexpected_week_statuses = set(data["WeekStatus"].unique()) - {"Weekday", "Weekend"}
    if unexpected_week_statuses:
        raise ValueError(
            "Unexpected WeekStatus values: "
            f"{sorted(unexpected_week_statuses)}."
        )

    data["Hour"] = data["date"].dt.hour
    data["Month"] = data["date"].dt.month
    data["Is_Weekend"] = data["WeekStatus"].eq("Weekend").astype(int)
    return data


def generate_charts(data: pd.DataFrame, output_dir: Path = CHARTS_DIR) -> None:
    if data.empty:
        raise ValueError("Cannot generate dashboard charts from an empty dataset.")
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename in OBSOLETE_CHART_FILES:
        obsolete_chart = output_dir / filename
        if obsolete_chart.is_file():
            obsolete_chart.unlink()

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "axes.labelcolor": "#64736d",
            "xtick.color": "#64736d",
            "ytick.color": "#64736d",
            "text.color": "#172923",
        }
    )

    hourly_means = (
        data.groupby("Hour")["Usage_kWh"].mean().reindex(range(24))
    )
    fig, axis = plt.subplots(figsize=(10.5, 4.4))
    hours = np.arange(24)
    axis.plot(
        hours,
        hourly_means.to_numpy(),
        color="#5b8f4c",
        linewidth=2.8,
        marker="o",
        markersize=4,
    )
    axis.fill_between(
        hours,
        hourly_means.to_numpy(),
        color="#b9e6a4",
        alpha=0.35,
    )
    axis.set_xticks(range(0, 24, 2))
    axis.set_xlabel("Hour of day")
    axis.set_ylabel("Mean energy per 15-minute reading (kWh)")
    axis.set_title("Observed energy consumption by hour", loc="left", pad=18, fontsize=15)
    axis.text(
        0.99,
        0.96,
        f"{len(data):,} source readings",
        transform=axis.transAxes,
        ha="right",
        va="top",
        color="#74817b",
        fontsize=8,
    )
    axis.grid(axis="y", color="#e5ebe6", linewidth=0.8)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color("#d9e1db")
    fig.tight_layout()
    fig.savefig(
        output_dir / CHARTS[0]["file"],
        dpi=180,
        bbox_inches="tight",
        facecolor="white",
    )
    plt.close(fig)

    load_summary = (
        data.groupby("Load_Type")["Usage_kWh"]
        .agg(["mean", "count"])
        .sort_values("mean")
    )
    load_labels = [load_type.replace("_", " ") for load_type in load_summary.index]
    fig, axis = plt.subplots(figsize=(8.8, 4.4))
    bars = axis.bar(
        load_labels,
        load_summary["mean"].to_numpy(),
        color=["#b7df8a", "#78aa66", "#375f4b"][: len(load_summary)],
        width=0.58,
        zorder=3,
    )
    bar_labels = [
        f"{mean:.1f} kWh\nn={count:,}"
        for mean, count in zip(
            load_summary["mean"], load_summary["count"], strict=True
        )
    ]
    axis.bar_label(bars, labels=bar_labels, padding=7, color="#40534a", fontsize=8)
    axis.set_ylabel("Mean energy per 15-minute reading (kWh)")
    axis.set_title(
        "Observed energy consumption by load type",
        loc="left",
        pad=18,
        fontsize=15,
    )
    axis.grid(axis="y", color="#e5ebe6", linewidth=0.8, zorder=0)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color("#d9e1db")
    fig.tight_layout()
    fig.savefig(
        output_dir / CHARTS[1]["file"],
        dpi=180,
        bbox_inches="tight",
        facecolor="white",
    )
    plt.close(fig)

    correlation = data[CORRELATION_COLUMNS].corr(method="pearson")
    matrix = correlation.to_numpy()
    fig, axis = plt.subplots(figsize=(11, 9.5))
    image = axis.imshow(matrix, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
    axis.set_xticks(range(len(CORRELATION_LABELS)), CORRELATION_LABELS)
    axis.set_yticks(range(len(CORRELATION_LABELS)), CORRELATION_LABELS)
    axis.tick_params(axis="x", labelrotation=42, labelsize=8)
    axis.tick_params(axis="y", labelsize=8)
    for row in range(matrix.shape[0]):
        for column in range(matrix.shape[1]):
            value = matrix[row, column]
            text_color = "white" if abs(value) >= 0.65 else "#263b30"
            axis.text(
                column,
                row,
                f"{value:.2f}",
                ha="center",
                va="center",
                color=text_color,
                fontsize=7,
            )
    axis.set_title(
        "Correlation across observed dataset values",
        loc="left",
        pad=18,
        fontsize=15,
    )
    colorbar = fig.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    colorbar.set_label("Pearson correlation")
    fig.tight_layout()
    fig.savefig(
        output_dir / CHARTS[2]["file"],
        dpi=180,
        bbox_inches="tight",
        facecolor="white",
    )
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate dashboard PNGs from the actual steel energy dataset."
    )
    parser.add_argument("--dataset-path", type=Path, default=DATA_PATH)
    parser.add_argument("--output-dir", type=Path, default=CHARTS_DIR)
    arguments = parser.parse_args()

    data = load_energy_dataset(arguments.dataset_path)
    generate_charts(data, arguments.output_dir)
    print(
        f"Generated {len(CHARTS)} PNG charts from {len(data):,} dataset rows "
        f"in {arguments.output_dir.resolve()}."
    )


if __name__ == "__main__":
    main()
