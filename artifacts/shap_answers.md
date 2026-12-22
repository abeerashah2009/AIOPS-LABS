1. Long-window features dominate: `roll_std_288` ranks first and `roll_mean_288` ranks third, suggesting that long-term operating variability and baseline changes are more informative than sudden short-window spikes.
2. `dayofweek` contributes materially, ranking second, while `hour` has a smaller contribution; this may indicate calendar-related patterns and creates a risk of schedule bias, where genuine anomalies outside learned patterns could be missed.
3. The additivity error is approximately zero, meaning the SHAP feature contributions reconstruct the model's raw prediction when added to the base value.
4. This makes alerts easier to audit because operators can inspect the individual feature contributions behind each prediction.
