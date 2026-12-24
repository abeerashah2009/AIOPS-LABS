1. Memory leak is expected to have the lowest recall because its anomaly signal ramps gradually from zero, making early incident windows resemble normal traffic.

2. CPU spike false negatives are most likely edge windows containing only 1-3 anomalous minutes. Their reconstruction error may be diluted by the normal minutes in the same window.

3. Lowering the percentile from 99.5 to 99.0 lowers the alert threshold. Recall should increase, while precision may decrease and false positives may increase. This is the trade-off between detecting more incidents and alert fatigue.
