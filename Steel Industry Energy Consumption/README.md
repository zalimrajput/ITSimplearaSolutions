# Steel Industry Energy Consumption

This project uses the saved scikit-learn pipeline with a FastAPI API and a Next.js frontend.

## Backend

The backend loads `backend/model/baseline_pipeline.joblib`. Its scikit-learn version is pinned to 1.6.1 to match the version recorded in the model artifact.

From the project root in PowerShell:

```powershell
py -3.11 -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Set-Location backend
python -m uvicorn main:app --reload --port 8000
```

The API is available at `http://localhost:8000`; interactive API documentation is at `http://localhost:8000/docs`.

| Endpoint | Purpose |
| --- | --- |
| `GET /` | API overview and endpoint links |
| `GET /health` | Model/service health |
| `GET /features` | Model feature metadata |
| `GET /dashboard` | Dashboard metrics and chart metadata |
| `POST /predict` | Predict energy consumption from seven original inputs |

The dashboard serves these pre-generated PNGs from `backend/static/charts/`: `energy_by_hour.png`, `energy_by_load_type.png`, and `correlation_heatmap.png`. Any additional PNG, JPEG, GIF, or WebP image placed in that folder is also listed on the dashboard automatically. The pre-generated charts were created from actual `Steel_industry_data.csv` values. If you have the CSV and want to regenerate them, place it at `backend/data/Steel_industry_data.csv` or pass its path with `python -m backend.generate_dashboard --dataset-path <path-to-csv>` from the project root. The API serves the existing chart images without needing the CSV at startup.

The prediction form submits `date`, both reactive-power values, both power factors, `NSM`, and `Load_Type`. FastAPI derives `Hour`, `Month`, `Day_of_week`, `Is_Weekend`, and `Power_Factor_Ratio` in `backend/feature_engineering.py`, then orders all 11 features to match the saved pipeline. A zero lagging power factor produces a missing ratio that is handled by the pipeline's numeric imputer. The target `Usage_kWh`, `CO2(tCO2)`, and `WeekStatus` are not submitted to the model.

## Frontend

In another PowerShell window:

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` if the FastAPI service uses a different address. For a different frontend origin, set `FRONTEND_ORIGINS` for the backend to a comma-separated list of allowed origins.

The home page links to the dashboard and prediction form. The prediction form collects only the original seven measurements; FastAPI creates the engineered model features before prediction.
