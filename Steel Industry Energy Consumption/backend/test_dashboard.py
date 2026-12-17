import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.chart_assets import CHARTS
from backend.main import dashboard


class DashboardChartsTests(unittest.TestCase):
    def test_dashboard_includes_images_added_to_charts_directory(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            charts_directory = Path(temporary_directory)
            for chart in CHARTS:
                (charts_directory / chart["file"]).touch()
            (charts_directory / "uploaded_energy_chart.webp").touch()
            (charts_directory / "notes.txt").touch()

            with patch("backend.main.CHARTS_DIR", charts_directory):
                result = dashboard()

        charts = result["charts"]
        self.assertEqual(
            [chart["file"] for chart in charts],
            [chart["file"] for chart in CHARTS] + ["uploaded_energy_chart.webp"],
        )
        self.assertEqual(charts[-1]["title"], "Uploaded Energy Chart")
        self.assertEqual(charts[-1]["image_url"], "/charts/uploaded_energy_chart.webp")


if __name__ == "__main__":
    unittest.main()
