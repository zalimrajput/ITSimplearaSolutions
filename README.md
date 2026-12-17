# Machine Learning Projects

This repository contains my machine learning projects, developed to solve real-world problems using data analysis, machine learning algorithms, and predictive modeling.

## Projects

### 1. AgriPak Farms – Low-Yield Risk Prediction

**Objective:** Predict whether an agricultural field is at risk of low yield before harvest.

- **Dataset:** 50,000 agricultural records
- **Model:** Logistic Regression (baseline)
- **Technologies:** Python, Pandas, NumPy, Scikit-learn, Matplotlib, Seaborn
- **Evaluation:** Accuracy, Precision, Recall, and F1-score

**Baseline Results:**
- Accuracy: 91.87%
- Precision: 88.84%
- Recall: 87.80%
- F1-score: 88.32%

### 2. AgriPak – Model Comparison and Selection

**Objective:** Compare multiple machine learning algorithms and select the best-performing model for low-yield risk prediction.

- **Models Evaluated:** Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, Linear SVM
- **Validation:** Stratified 5-Fold Cross-Validation
- **Model Selection:** Gradient Boosting, based on the highest mean cross-validation recall.

**Selected Model – Gradient Boosting:**

Cross-Validation Results:
- Accuracy: 91.93% ± 0.27%
- Precision: 88.86% ± 0.70%
- Recall: 87.99% ± 0.78%
- F1-score: 88.42% ± 0.38%

Test Results:
- Accuracy: 91.83%
- Precision: 88.72%
- Recall: 87.83%
- F1-score: 88.27%

### 3. Steel Industry – Energy Consumption Prediction

**Objective:** Predict industrial energy consumption (kWh) based on electrical measurements, power factors, operating conditions, and time-related features.

**Dataset:** 35,040 records of steel industry energy consumption.

**Approach:**
- Data cleaning and exploratory data analysis (EDA).
- Feature engineering to extract time-based and electrical features.
- Correlation analysis and feature importance evaluation.
- Comparison of Linear Regression, Ridge, Decision Tree, and Random Forest.
- Preprocessing and prediction using a saved machine learning pipeline.

**Selected Model – Random Forest:**
- MAE: 0.263 kWh
- RMSE: 0.766 kWh
- R² Score: 0.999483
- Mean Cross-Validation RMSE: 0.906 kWh

**Application:**
- FastAPI backend for energy consumption predictions.
- Next.js frontend for user interaction.
- Interactive dashboard with energy consumption visualizations.
- Automatic feature engineering from user-provided operating measurements.

**Technologies:** Python, Pandas, NumPy, Scikit-learn, FastAPI, Next.js, TypeScript, Matplotlib, Joblib.

---

## Technologies Used

- Python
- Machine Learning
- Data Analysis and Feature Engineering
- Pandas and NumPy
- Scikit-learn
- Matplotlib and Seaborn
- FastAPI
- Next.js and TypeScript
- Git and GitHub

---

## Clone Repository

Git LFS is used to store large trained model files. Install Git LFS before cloning to download the complete projects and their models.

```bash
git lfs install
git clone https://github.com/zalimrajput/ITSimplearaSolutions.git
cd ITSimplearaSolutions
git lfs pull
```

## Run Steel Industry Energy Prediction Project

The Steel Energy project contains a separate FastAPI backend and Next.js frontend.

### 1. Start the Backend

Open a terminal:

```powershell
cd "Steel Industry Energy Consumption/backend"

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

uvicorn main:app --reload
```

Backend API:

```text
http://localhost:8000
```

### 2. Start the Frontend

Open another terminal:

```powershell
cd "Steel Industry Energy Consumption/frontend"

npm install
npm run dev
```

Frontend:

```text
http://localhost:3000
```

**Note:** The trained Random Forest pipeline is stored in `backend/model/baseline_pipeline.joblib` and is managed through Git LFS. Make sure Git LFS has downloaded the actual model before running predictions.

For complete project details, setup instructions, implementation, and results, refer to the individual README inside each project folder.
