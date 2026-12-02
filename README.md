# Machine Learning Projects

This repository contains my machine learning projects, developed to solve real-world problems using data analysis, machine learning algorithms, and predictive modeling.

## Projects

### 1. AgriPak Farms – Low-Yield Risk Prediction

**Objective:** Predict whether an agricultural field is at risk of low yield before harvest.

**Dataset:** 50,000 agricultural records

#### Week 1 – Data Cleaning, EDA, and Baseline Model

- **Model:** Logistic Regression
- **Technologies:** Python, Pandas, NumPy, Scikit-learn, Matplotlib, Seaborn
- **Evaluation:** Accuracy, Precision, Recall, and F1-score

**Baseline Results:**
- Accuracy: 91.87%
- Precision: 88.84%
- Recall: 87.80%
- F1-score: 88.32%

#### Week 2 – Model Comparison and Selection

- **Models Evaluated:** Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, Linear SVM
- **Validation:** Stratified 5-Fold Cross-Validation
- **Evaluation Metrics:** Accuracy, Precision, Recall, and F1-score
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

**Model Selection Justification:** Recall was prioritized because missing a field genuinely at risk of low yield could prevent timely investigation or intervention before harvest.

## Technologies Used

- Python
- Machine Learning
- Data Analysis
- Pandas and NumPy
- Scikit-learn
- Matplotlib and Seaborn
