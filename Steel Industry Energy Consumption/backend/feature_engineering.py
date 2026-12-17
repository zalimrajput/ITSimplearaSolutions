from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import pandas as pd


def engineer_features(values: Mapping[str, Any]) -> dict[str, Any]:
    timestamp = pd.to_datetime(values["date"], errors="raise")
    lagging_power_factor = values["Lagging_Current_Power_Factor"]
    leading_power_factor = values["Leading_Current_Power_Factor"]

    return {
        "Lagging_Current_Reactive.Power_kVarh": values[
            "Lagging_Current_Reactive.Power_kVarh"
        ],
        "Leading_Current_Reactive_Power_kVarh": values[
            "Leading_Current_Reactive_Power_kVarh"
        ],
        "Lagging_Current_Power_Factor": lagging_power_factor,
        "Leading_Current_Power_Factor": leading_power_factor,
        "NSM": values["NSM"],
        "Day_of_week": timestamp.day_name(),
        "Load_Type": values["Load_Type"],
        "Hour": timestamp.hour,
        "Month": timestamp.month,
        "Is_Weekend": int(timestamp.day_of_week >= 5),
        "Power_Factor_Ratio": (
            leading_power_factor / lagging_power_factor
            if lagging_power_factor != 0
            else float("nan")
        ),
    }
