# LAB 17
# Machine Learning Mathematics and Python Implementation II

==================================================

## TASK 1: DATASET GENERATION AND STANDARDISATION

### Objective
To generate a reproducible telemetry dataset and implement standardisation from scratch.

### Notes
- Generated 6000 telemetry records.
- Divided the dataset into training, validation and testing sets.
- Used a fixed random seed to ensure reproducibility.
- Implemented a Standardizer using NumPy.
- Calculated mean and standard deviation using training data only.
- Replaced zero standard deviation with 1 to avoid division by zero.
- Compared the implementation with Scikit-learn StandardScaler.

### Dataset Split
- Training: 3600 rows
- Validation: 1200 rows
- Testing: 1200 rows

### Result
The dataset was generated successfully. The custom standardisation results matched Scikit-learn.

==================================================

## TASK 2: LINEAR REGRESSION

### Objective
To implement linear regression using mathematical formulas and optimisation techniques.

### Notes
- Implemented the closed-form solution.
- Used the normal equation with a linear system solver.
- Implemented Gradient Descent.
- Calculated the Hessian matrix.
- Tested Ridge regularisation.
- Compared predictions using MSE and R².

### Results
- Test R²: 0.9559
- Test RMSE: 10.39 ms
- Closed-form and least-squares maximum difference: 1.14e-13
- Gradient Descent and closed-form maximum difference: 1.14e-13

### Conclusion
Standardisation improved the numerical conditioning of the regression problem.

==================================================

## TASK 3: LOGISTIC REGRESSION

### Objective
To implement binary logistic regression from first principles.

### Notes
- Implemented a numerically stable sigmoid function.
- Implemented binary cross-entropy loss.
- Calculated the gradient manually.
- Kept the bias term unregularised.
- Performed numerical gradient checking.
- Implemented Gradient Descent.
- Compared the coefficients with Scikit-learn.

### Results
- Gradient check error: 2.00e-11
- Validation accuracy: 98.17%
- Gradient Descent iterations: 1102
- Maximum coefficient difference from Scikit-learn: 6.89e-05

### Conclusion
The custom logistic regression implementation produced results close to Scikit-learn.

==================================================

## TASK 4: MODEL EVALUATION METRICS

### Objective
To implement classification evaluation metrics and threshold optimisation.

### Notes
Implemented the following metrics:
- Confusion Matrix
- Precision
- Recall
- F1-Score
- ROC AUC
- Expected Classification Cost

Also:
- Implemented rank-based ROC AUC.
- Implemented deterministic K-Fold cross-validation.
- Used fold-local standardisation to prevent data leakage.
- Tested different classification thresholds.

### Results
- Test ROC AUC: 0.9996
- Default threshold: 0.5
- F1-optimal validation threshold: 0.3187
- Cost-optimal validation threshold: 0.1579

### Conclusion
Threshold selection changes the balance between false positives and false negatives.

==================================================

## TASK 5: PRINCIPAL COMPONENT ANALYSIS (PCA)

### Objective
To implement PCA using Singular Value Decomposition.

### Notes
- Centred the training data.
- Applied Singular Value Decomposition (SVD).
- Calculated explained variance.
- Implemented dimensionality reduction.
- Calculated reconstruction error.
- Compared PCA with covariance eigen decomposition.
- Compared results with Scikit-learn.

### Results
- Components required for 90% variance: 3
- Explained variance: 91.9%
- Eigenvalue maximum difference: 1.33e-14
- Scikit-learn variance ratio difference: 0
- Test ROC AUC: 0.9981

### Conclusion
PCA reduced the number of dimensions while retaining most of the information.

==================================================

## TASK 6: MULTIVARIATE GAUSSIAN ANOMALY DETECTION

### Objective
To detect unusual observations using a multivariate Gaussian distribution.

### Notes
- Implemented covariance matrix calculation.
- Used Cholesky decomposition.
- Calculated Mahalanobis distance.
- Calculated multivariate Gaussian log probability.
- Applied chi-square anomaly thresholds.
- Tested singular covariance matrices.
- Tested covariance shrinkage.

### Results
- SciPy log probability maximum difference: 1.36e-12
- Chi-square threshold: 26.124
- Normal validation mean squared distance: 8.216
- False positive rate: 0.0009
- Test ROC AUC: 0.9999
- Precision: 0.993
- Recall: 0.987
- F1-score: 0.990

### Conclusion
Cholesky decomposition worked correctly for positive-definite covariance matrices. Shrinkage helped handle the singular covariance test.

==================================================

## TASK 7: NEURAL NETWORK FROM SCRATCH

### Objective
To implement a neural network using NumPy without relying on a deep learning framework for the model implementation.

### Notes
- Implemented a one-hidden-layer neural network.
- Used tanh activation.
- Used softmax for output probabilities.
- Implemented forward propagation.
- Implemented backpropagation.
- Used Adam optimisation.
- Performed numerical gradient checking.
- Tested a deliberate derivative error and corrected it.

### Results
- Maximum gradient check error: 1.97e-10
- Test accuracy: 99.92%
- Macro F1-score: 0.9977
- Training completed successfully.

### Conclusion
The neural network correctly learned the telemetry patterns and classified the incident categories.

==================================================

## TASK 8: BATCH SCORING AND INCIDENT REPORT

### Objective
To combine trained machine learning models and generate incident reports from new telemetry data.

### Notes
- Generated a new batch of 500 telemetry records.
- Used the saved logistic regression model.
- Used the Gaussian anomaly detector.
- Used the MLP root-cause classifier.
- Combined the model outputs.
- Generated JSON incident reports.
- Tested missing columns and NaN values.
- Verified deterministic report generation.
- Created automated unit tests.

### Results
- Total records: 500
- Incident records: 65
- Generated alerts: 64
- Classifier alerts: 59
- Anomaly detector alerts: 64
- Alerts detected by both: 59
- Precision: 1.0000
- Recall: 0.9846
- F1-score: 0.9922
- Root-cause accuracy: 1.0000
- Unit tests: 7 passed

### Conclusion
The batch scoring pipeline successfully combined all three models and generated reproducible incident reports.

==================================================

## FINAL VALIDATION

### Validation Results
- Task 1: PASS
- Task 2: PASS
- Task 3: PASS
- Task 4: PASS
- Task 5: PASS
- Task 6: PASS
- Task 7: PASS
- Task 8: PASS
- Deterministic reports: PASS
- Unit tests: PASS

### Final Status
11/11 validation checks passed.

==================================================

## PROJECT STRUCTURE

- src/       : Python source code
- data/      : Dataset files
- models/    : Saved machine learning models
- reports/   : Generated JSON reports
- tests/     : Automated tests
- evidence/  : Task-wise evidence
- validate.py: Final validation script

==================================================

## COMMANDS

Activate virtual environment:

    source .venv/bin/activate

Run unit tests:

    pytest -v

Run final validation:

    python validate.py

Run batch scoring:

    python src/score_batch.py

==================================================

## FINAL CONCLUSION

In this lab, I implemented machine learning mathematics and algorithms from scratch using Python and NumPy.

I worked with linear regression, logistic regression, evaluation metrics, PCA, Gaussian anomaly detection and neural networks.

Finally, I combined the trained models into a batch scoring pipeline for incident detection and root-cause classification.

All eight tasks were completed successfully, and all 11 final validation checks passed.
