# Task 3: Baseline pipeline analysis

1. RandomForest uses labelled incident history; IsolationForest trains without labels.
2. RandomForest achieved stronger validation performance on this synthetic dataset.
3. IsolationForest achieved useful unsupervised detection with recall 0.731.
4. For paging, recall helps catch incidents while precision limits alert fatigue.
5. Lowering a decision threshold can increase recall but may also increase false alerts.
6. Top RandomForest feature was latency (importance 0.248), followed by disk_io,
   mem and cpu.
7. Evaluation used chronological training and validation partitions, not random
   shuffling.

Validation results:
- IsolationForest: precision 0.597, recall 0.731, F1 0.657,
  ROC-AUC 0.967, average precision 0.699.
- RandomForest: precision 0.993, recall 0.917, F1 0.953,
  ROC-AUC 1.000, average precision 0.994.

# Task 7 notes
1. Without labels, take "normal" data from periods with no incident tickets and filter obvious outliers before training.
2. A slowly rising reconstruction error indicates concept drift. Monitor it, then retrain on recent data on a schedule or when drift thresholds trip.
