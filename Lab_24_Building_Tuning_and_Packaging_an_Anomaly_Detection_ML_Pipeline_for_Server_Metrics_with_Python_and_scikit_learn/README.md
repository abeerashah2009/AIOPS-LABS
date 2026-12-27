# Lab 24 - Anomaly Detection ML Pipeline

## 1. Lab Overview
Build, tune, test and package a Machine Learning pipeline for detecting anomalies in server metrics using Python and scikit-learn.

## 2. Technologies Used
- Python 3.12
- NumPy
- Pandas
- Scikit-learn
- PyTorch
- Matplotlib
- Joblib
- Pytest
- Jupyter Notebook
- ML packaging with setuptools and wheel

## 3. Project Structure
- `src/metricsad/` - Main Python package
- `scripts/` - Training, tuning and notebook scripts
- `tests/` - Automated tests
- `data/` - Generated server metrics
- `models/` - Trained model files
- `reports/` - Evaluation results and reports
- `notebooks/` - Jupyter report notebook
- `evidence/` - Lab task evidence

## 4. Main Tasks Completed
- Created synthetic server metrics dataset.
- Implemented rolling feature engineering.
- Built Isolation Forest and Random Forest baselines.
- Used chronological data splitting.
- Tuned Random Forest with RandomizedSearchCV.
- Optimised anomaly classification threshold.
- Developed command-line scoring tool.
- Added automated tests with pytest.
- Trained and evaluated a PyTorch autoencoder.
- Generated an executable Jupyter HTML report.
- Built and tested the Python wheel package.

## 5. Model Evaluation

### Tuned Random Forest
- Precision: 1.000
- Recall: 0.937
- F1-score: 0.967
- ROC-AUC: 1.000
- Average Precision: 0.994

### Other Models
Isolation Forest and Autoencoder comparison results are available in:

`reports/comparison.json`

## 6. Install Project

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## 7. Run Tests

```bash
pytest -q
```

## 8. Score New Server Metrics

```bash
metricsad-score \
  --model models/model.joblib \
  --meta models/model_meta.json \
  --input data/new_week.csv \
  --output reports/new_week_scored.csv
```

## 9. Generate HTML Report

```bash
python scripts/make_notebook.py

jupyter nbconvert --to html --execute notebooks/report.ipynb \
  --ExecutePreprocessor.kernel_name=metricsad \
  --ExecutePreprocessor.timeout=120 \
  --output-dir reports
```

Generated report:

`reports/report.html`

## 10. Build Python Wheel

```bash
python -m build --wheel
```

Package:

`dist/metricsad-0.1.0-py3-none-any.whl`

## 11. Wheel Installation Test

The wheel was installed in a separate virtual environment. Package import and CLI help were verified, and its scoring output matched the original CLI output.

## 12. Final Status
Lab 24 tasks completed and validated. The project includes the ML pipeline, automated tests, model comparison, executable report and installable wheel.
