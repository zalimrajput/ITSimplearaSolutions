from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from sklearn.pipeline import Pipeline


@dataclass(frozen=True)
class FeatureSpec:
    name: str
    label: str
    kind: Literal["number", "select"]
    description: str
    default: float | int | str
    minimum: float | int | None = None
    maximum: float | int | None = None
    step: float | int | None = None
    options: tuple[str, ...] = ()


FEATURE_DETAILS: dict[str, tuple[str, str, float | int | None, float | int | None, float | int | None]] = {
    "Lagging_Current_Reactive.Power_kVarh": (
        "Lagging reactive power",
        "Lagging current reactive power, in kVarh.",
        0,
        None,
        0.01,
    ),
    "Leading_Current_Reactive_Power_kVarh": (
        "Leading reactive power",
        "Leading current reactive power, in kVarh.",
        0,
        None,
        0.01,
    ),
    "Lagging_Current_Power_Factor": (
        "Lagging power factor",
        "Lagging current power factor, from 0 to 100.",
        0,
        100,
        0.01,
    ),
    "Leading_Current_Power_Factor": (
        "Leading power factor",
        "Leading current power factor, from 0 to 100.",
        0,
        100,
        0.01,
    ),
    "NSM": (
        "Seconds from midnight",
        "Time of day represented as seconds after midnight.",
        0,
        86399,
        1,
    ),
    "Day_of_week": (
        "Day of week",
        "Day category used by the trained pipeline.",
        None,
        None,
        None,
    ),
    "Load_Type": (
        "Load type",
        "Production load category used by the trained pipeline.",
        None,
        None,
        None,
    ),
    "Hour": (
        "Hour",
        "Hour of day, from 0 to 23.",
        0,
        23,
        1,
    ),
    "Month": (
        "Month",
        "Month of year, from 1 to 12.",
        1,
        12,
        1,
    ),
    "Is_Weekend": (
        "Weekend",
        "Use 1 for a weekend day and 0 otherwise.",
        0,
        1,
        1,
    ),
    "Power_Factor_Ratio": (
        "Power factor ratio",
        "Power factor ratio feature used by the trained pipeline.",
        0,
        None,
        None,
    ),
}

PREFERRED_CATEGORIES = {
    "Day_of_week": "Monday",
    "Load_Type": "Medium_Load",
}


def build_feature_catalog(pipeline: Pipeline) -> list[FeatureSpec]:
    """Build the UI schema and defaults from the fitted preprocessing pipeline."""
    feature_names = [str(name) for name in pipeline.feature_names_in_]
    unknown_features = set(feature_names) - FEATURE_DETAILS.keys()
    missing_features = FEATURE_DETAILS.keys() - set(feature_names)
    if unknown_features or missing_features:
        raise RuntimeError(
            "The saved model feature schema does not match the application. "
            f"Unknown: {sorted(unknown_features)}; missing: {sorted(missing_features)}."
        )

    preprocessor = pipeline.named_steps["preprocessor"]
    numeric_columns = next(
        columns for name, _, columns in preprocessor.transformers_ if name == "num"
    )
    numeric_imputer = preprocessor.named_transformers_["num"].named_steps["imputer"]
    numeric_defaults = dict(zip(numeric_columns, numeric_imputer.statistics_, strict=True))

    categorical_columns = next(
        columns for name, _, columns in preprocessor.transformers_ if name == "cat"
    )
    encoder = preprocessor.named_transformers_["cat"].named_steps["encoder"]
    categories = {
        name: [str(value) for value in options]
        for name, options in zip(categorical_columns, encoder.categories_, strict=True)
    }

    integer_features = {"NSM", "Hour", "Month", "Is_Weekend"}
    catalog: list[FeatureSpec] = []
    for name in feature_names:
        label, description, minimum, maximum, step = FEATURE_DETAILS[name]
        if name in categories:
            options = categories[name]
            preferred = PREFERRED_CATEGORIES[name]
            default = preferred if preferred in options else options[0]
            catalog.append(
                FeatureSpec(
                    name=name,
                    label=label,
                    kind="select",
                    description=description,
                    default=default,
                    options=tuple(options),
                )
            )
            continue

        median = float(numeric_defaults[name])
        default_value: float | int = round(median) if name in integer_features else median
        catalog.append(
            FeatureSpec(
                name=name,
                label=label,
                kind="number",
                description=description,
                default=default_value,
                minimum=minimum,
                maximum=maximum,
                step=step,
            )
        )

    return catalog


def serialize_feature_catalog(pipeline: Pipeline) -> list[dict[str, object]]:
    return [
        {
            **asdict(feature),
            "options": list(feature.options),
        }
        for feature in build_feature_catalog(pipeline)
    ]
