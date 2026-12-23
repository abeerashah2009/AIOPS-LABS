# Advanced ML for AIOps: Gradient Boosting, Autoencoder Anomaly Detection and Explainability

## Overview

This lab explores machine-learning techniques for detecting anomalies in operational time-series data and classifying system logs. It covers exploratory data analysis, temporal feature engineering, gradient-boosting models, hyperparameter optimization, explainability, unsupervised detection, log classification, and MLflow model serving.

The main time-series experiment uses the NAB machine-temperature dataset. A separate log-classification experiment uses a sample of BGL system logs.

## Objectives

- Explore time-series data and labelled anomaly windows.
- Engineer temporal and rolling statistical features.
- Compare XGBoost and LightGBM baselines.
- Tune LightGBM with Optuna and track experiments using MLflow.
- Explain model predictions using SHAP.
- Compare a PyTorch autoencoder with Isolation Forest.
- Train log anomaly classifiers and investigate potential target leakage.
- Register and serve a model through the MLflow REST API.

## Tools and Technologies

- Python 3.12
- pandas and NumPy
- scikit-learn
- XGBoost and LightGBM
- Optuna
- MLflow
- SHAP
- PyTorch
- Matplotlib

## Task 1 — Exploratory Data Analysis

The machine-temperature dataset contains 22,695 observations, sampled at a median interval of five minutes. Four labelled anomaly windows were identified, containing 2,268 labelled points (approximately 10%).

The analysis included:
- Dataset structure and value distribution.
- Anomaly-window inspection.
- Time-based training, validation and test splits.
- Seasonal-Trend decomposition using STL.
- Stationarity testing using the Augmented Dickey-Fuller test.

Key observations:
- Standard deviation of the STL residual: 7.61.
- Mean absolute residual inside anomaly windows: 8.13.
- Mean absolute residual outside anomaly windows: 3.45.
- ADF statistic: -7.650; p-value approximately 0.

Evidence: `evidence/task-1-eda.txt`

## Task 2 — Feature Engineering and Baseline Models

A temporal feature pipeline generated 17 features, including:
- Lag values.
- First and twelfth differences.
- Rolling means and standard deviations.
- Long-window z-score.
- Deviation from rolling mean.
- Hour and day-of-week features.

The resulting feature matrix contained 22,408 rows and 17 columns. Duplicate timestamps were handled during feature alignment, and feature verification passed.

Baseline test results:

| Model | ROC-AUC | PR-AUC | F1 at 0.5 |
|---|---:|---:|---:|
| XGBoost | 0.833 | 0.240 | 0.000 |
| LightGBM | 0.860 | 0.277 | 0.000 |

MLflow tracked both baseline runs under the `aiops-machine-temp` experiment.

Evidence:
- `evidence/task-2-features.txt`
- `evidence/task-2-training.txt`
- `evidence/task-2-mlflow-runs.txt`

## Task 3 — Optuna Tuning and Model Registry

Optuna ran 30 LightGBM optimization trials using validation PR-AUC as the optimization metric.

- Best validation PR-AUC: 0.619
- Test ROC-AUC: 0.865
- Test PR-AUC: 0.299

The tuned model was registered in MLflow as `machine-temp-anomaly`, version 1, with the alias `champion`.

Evidence:
- `evidence/task-3-tuning.txt`
- `evidence/task-3-trial-count.txt`
- `evidence/task-3-registry.txt`

## Task 4 — SHAP Explainability

SHAP TreeExplainer was used to examine feature contributions for the tuned LightGBM model.

The SHAP matrix contained 5,370 test observations and 17 features. Maximum additivity error was approximately `8.44e-15`.

The leading global features were:
1. `roll_std_288`
2. `dayofweek`
3. `roll_mean_288`
4. `roll_mean_36`
5. `roll_mean_12`

Long-window variability and baseline features were important to model predictions. The contribution of `dayofweek` also highlights the need to check for calendar-related bias when deploying anomaly detection systems.

Evidence:
- `evidence/task-4-shap.txt`
- `artifacts/shap_answers.md`

## Task 5 — Autoencoder vs Isolation Forest

A PyTorch autoencoder was trained on normal training windows. Its architecture used a 36-feature input window with a compressed latent representation. Reconstruction error was used as the anomaly score.

Results:

| Method | ROC-AUC | PR-AUC | False-alarm episodes |
|---|---:|---:|---:|
| Autoencoder | 0.883 | 0.326 | 4 |
| Isolation Forest | 0.991 | 0.875 | 13 |

The autoencoder produced fewer false-alarm episodes in this experiment, while Isolation Forest achieved stronger ROC-AUC and PR-AUC.

The recorded threshold comparison runs produced identical results. Threshold sensitivity was therefore not established by those runs and should be rechecked before drawing conclusions about threshold selection.

Evidence:
- `evidence/task-5-autoencoder.txt`
- `evidence/task-5-q098.txt`
- `evidence/task-5-q0999.txt`

## Task 6 — Log Anomaly Classification and Leakage Analysis

A BGL log sample of 2,000 records was explored. It contained 143 alert records.

Two classifier feature configurations were compared:

| Feature configuration | Features | PR-AUC | F1 |
|---|---:|---:|---:|
| Content and metadata | 341 | 0.996 | 0.976 |
| Content only | 331 | 0.995 | 0.976 |

The metadata model ranked `Level_FATAL` highly. Since log level and component metadata can be closely related to the alert label, they may introduce target leakage.

The content-only model was selected as the safer candidate for further validation. A chronological split and validation on production logs would be required before deployment.

Evidence:
- `evidence/task-6-exploration.txt`
- `evidence/task-6-classifier.txt`
- `artifacts/shap_answers.md`

## Task 7 — MLflow REST Model Serving

The registered model `machine-temp-anomaly` version 1 was served through the MLflow REST API on port 5001.

Validation performed:
- REST `/ping` returned HTTP 200.
- A five-row request was accepted by `/invocations`.
- A deliberately malformed request with the required `value` feature removed was rejected by MLflow schema enforcement.

The smoke-test prediction was `[0, 0, 0, 0, 0]`, while the corresponding actual labels were `[0, 0, 0, 1, 1]`. This confirms that the serving endpoint accepted the valid request, but the sample did not demonstrate detection of those two anomaly points. Further model and threshold evaluation is needed before production use.

Evidence: `evidence/task-7-serving.txt`

## Repository Structure

```text
Lab_1_Advanced_ML_for_AIOps_Gradient_Boosting_Autoencoder_Anomaly_Detection_and_Explainability/
├── src/
│   ├── common.py
│   ├── eda.py
│   ├── features.py
│   ├── train_baseline.py
│   ├── tune.py
│   ├── explain.py
│   ├── autoencoder.py
│   └── logs_clf.py
├── evidence/
│   ├── task-1-eda.txt
│   ├── task-2-features.txt
│   ├── task-2-training.txt
│   ├── task-2-mlflow-runs.txt
│   ├── task-3-tuning.txt
│   ├── task-3-trial-count.txt
│   ├── task-3-registry.txt
│   ├── task-4-shap.txt
│   ├── task-5-autoencoder.txt
│   ├── task-5-q098.txt
│   ├── task-5-q0999.txt
│   ├── task-6-exploration.txt
│   ├── task-6-classifier.txt
│   └── task-7-serving.txt
├── artifacts/
│   └── shap_answers.md
├── .gitignore
└── README.md
```

## Conclusion

This lab implemented and compared supervised and unsupervised approaches to AIOps anomaly detection. LightGBM improved over the baseline after Optuna tuning, SHAP provided interpretable feature contributions, and Isolation Forest performed strongly on the selected time-series test set. The log experiment highlighted the importance of checking metadata for target leakage.

The MLflow registry and REST serving workflow was also exercised, including input-schema rejection. The serving smoke test exposed missed anomalies in its small sample, so further evaluation is required before operational deployment.

Generated datasets, model files, plots, caches, and local serving payloads are excluded from version control. Task evidence and implementation files are retained in the repository.
