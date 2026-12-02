# AgriPak Farms — Low-Yield Risk Prediction

## Week 2: Model Comparison and Selection

### Objective
Compare five classifiers using stratified 5-fold cross-validation on the Week 1 training data, evaluate on the untouched Week 1 test set, and select one project model.

### Dataset and split
- Target: `low_yield_risk`; positive class `1` = Low-Yield Risk
- Training rows: 40,000
- Test rows: 10,000
- Input features: 9
- Exact Week 1 80/20 split reused; no new split or re-cleaning.

### Models
Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, Linear SVM (`LinearSVC`). LinearSVC is used instead of kernel SVC because this dataset has approximately 50,000 rows.

### Method
- Stratified 5-fold CV on training data only.
- CV values are mean and sample standard deviation across folds.
- Preprocessing is inside each model Pipeline: numeric median imputation and scaling; categorical most-frequent imputation and one-hot encoding.
- Each model is then fitted on all training data and evaluated on the same untouched test set.
- Precision, recall and F1 refer to positive class 1.

### Model comparison

| Model | CV Accuracy (mean ± std) | CV Precision (mean ± std) | CV Recall (mean ± std) | CV F1 (mean ± std) | Test Accuracy | Test Precision | Test Recall | Test F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gradient Boosting | 0.9193 ± 0.0027 | 0.8886 ± 0.0070 | 0.8799 ± 0.0078 | 0.8842 ± 0.0038 | 0.9183 | 0.8872 | 0.8783 | 0.8827 |\n| Logistic Regression | 0.9208 ± 0.0028 | 0.8935 ± 0.0037 | 0.8785 ± 0.0082 | 0.8859 ± 0.0044 | 0.9187 | 0.8884 | 0.8780 | 0.8832 |\n| Linear SVM | 0.9210 ± 0.0030 | 0.8948 ± 0.0039 | 0.8774 ± 0.0084 | 0.8860 ± 0.0046 | 0.9194 | 0.8909 | 0.8771 | 0.8840 |\n| Random Forest | 0.9146 ± 0.0031 | 0.8912 ± 0.0030 | 0.8613 ± 0.0100 | 0.8759 ± 0.0051 | 0.9160 | 0.8923 | 0.8643 | 0.8781 |\n| Decision Tree | 0.8825 ± 0.0047 | 0.8294 ± 0.0048 | 0.8363 ± 0.0133 | 0.8328 ± 0.0076 | 0.8814 | 0.8245 | 0.8400 | 0.8322 |\n
### Selected project model: Gradient Boosting

**Selection rule:** Highest mean CV recall for class 1; mean CV F1 is the first tie-breaker, followed by mean CV precision. Test scores were not used for selection.

**Business justification:** A false negative is a genuinely low-yield-risk field predicted as not at risk. Missing such a field may prevent timely investigation or intervention before harvest, so recall is the primary metric. Precision also matters because false alarms can consume inspection time and farm resources. F1 summarizes the precision/recall balance. AgriPak should confirm the real costs of missed fields and false alarms before operational deployment.

Selected model CV scores:
- Accuracy: 0.9193 ± 0.0027
- Precision: 0.8886 ± 0.0070
- Recall: 0.8799 ± 0.0078
- F1: 0.8842 ± 0.0038

Selected model test scores:
- Accuracy: 0.9183
- Precision: 0.8872
- Recall: 0.8783
- F1: 0.8827

### CV versus test
Gaps greater than 5 percentage points are flagged in `reports/cv_test_gap_analysis.csv` for review. This is a descriptive threshold, not a statistical significance test. Differences may reflect overfitting, sampling variation or differing sample difficulty; a gap alone does not prove leakage.

### Generated files
- `reports/model_comparison.csv`
- `reports/cv_test_gap_analysis.csv`
- `reports/cv_mean_scores.png`
- `reports/selected_model_confusion_matrix.png`
- `reports/model_selection_summary.json`
- `models/selected_project_model.joblib`
- `data/processed/` — copies of the four Week 1 split files
