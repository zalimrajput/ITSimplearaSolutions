import unittest
from unittest.mock import patch

import pandas as pd

from backend.main import EXPECTED_MODEL_FEATURES, PredictionInput, predict


class CapturingPipeline:
    def __init__(self) -> None:
        self.named_steps = {"model": object()}
        self.input_frame: pd.DataFrame | None = None

    def predict(self, input_frame: pd.DataFrame) -> list[float]:
        self.input_frame = input_frame.copy()
        return [123.45]


class FeatureEngineeringTests(unittest.TestCase):
    def test_prediction_engineers_inputs_in_saved_model_order(self) -> None:
        pipeline = CapturingPipeline()
        request = PredictionInput(
            date="2026-12-12T10:30",
            **{
                "Lagging_Current_Reactive.Power_kVarh": 4.5,
                "Leading_Current_Reactive_Power_kVarh": 1.5,
                "Lagging_Current_Power_Factor": 50,
                "Leading_Current_Power_Factor": 75,
                "NSM": 37800,
                "Load_Type": "Medium_Load",
            },
        )

        with patch("backend.main.PIPELINE", pipeline):
            result = predict(request)

        self.assertEqual(result["prediction"], 123.45)
        self.assertEqual(result["unit"], "kWh")
        self.assertEqual(list(pipeline.input_frame.columns), EXPECTED_MODEL_FEATURES)
        self.assertEqual(pipeline.input_frame.loc[0, "Day_of_week"], "Saturday")
        self.assertEqual(pipeline.input_frame.loc[0, "Hour"], 10)
        self.assertEqual(pipeline.input_frame.loc[0, "Month"], 12)
        self.assertEqual(pipeline.input_frame.loc[0, "Is_Weekend"], 1)
        self.assertEqual(pipeline.input_frame.loc[0, "Power_Factor_Ratio"], 1.5)
        self.assertNotIn("date", pipeline.input_frame.columns)

    def test_zero_lagging_power_factor_becomes_missing_ratio(self) -> None:
        request = PredictionInput(
            date="2026-12-14T08:00",
            **{
                "Lagging_Current_Reactive.Power_kVarh": 4.5,
                "Leading_Current_Reactive_Power_kVarh": 1.5,
                "Lagging_Current_Power_Factor": 0,
                "Leading_Current_Power_Factor": 75,
                "NSM": 28800,
                "Load_Type": "Medium_Load",
            },
        )
        pipeline = CapturingPipeline()

        with patch("backend.main.PIPELINE", pipeline):
            predict(request)

        self.assertTrue(
            pd.isna(pipeline.input_frame.loc[0, "Power_Factor_Ratio"])
        )


if __name__ == "__main__":
    unittest.main()
