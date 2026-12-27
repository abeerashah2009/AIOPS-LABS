# Task 5: Traffic Forecasting for Capacity Planning

## Objective
Compare seasonal-naive forecasting with gradient boosting and generate P95 capacity forecasts.

## Implementation
- Created src/forecast.py
- Implemented mape()
- Implemented seasonal_naive()
- Created calendar-based features.
- Trained HistGradientBoostingRegressor.
- Generated 95th-percentile forecasts.
- Calculated daily replica requirements.

## Forecast Horizon
2024-03-11 to 2024-03-14 (96 hours).

## Model Evaluation

| Metric | Seasonal Naive | Gradient Boost |
|---|---:|---:|
| MAE | 29.06 | 4.13 |
| MAPE | 4.68% | 0.81% |

## P95 Forecast
- P95 coverage: 86.5%
- Target coverage: 95%
- Replica capacity: 250 requests/minute.
- Forecast replicas: 4 per day.

## Interpretation
Gradient Boosting significantly outperformed the seasonal-naive baseline.
The seasonal-naive model struggled on Monday because it copied
Sunday's lower weekend traffic.

P95 coverage was 86.5%, below the 95% target.
This indicates that the quantile forecast needs calibration
before being relied upon for production capacity planning.

## Output Files
- results/forecast.json
- results/task5-forecast-run.txt

## Status
SUCCESS - Forecasting implementation and evaluation completed.
