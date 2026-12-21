# Detector Thresholds (z05)

| Detector | Formula | Flag when |
| :--- | :--- | :--- |
| Z-score | (x - mean) / sd | abs > 3.0 (2.5 if n < 10) |
| Modified Z | 0.6745 (x - median) / MAD | abs > 3.5 |
| IQR fence | Q1 - 1.5 IQR, Q3 + 1.5 IQR | outside |

Consensus: two or more detectors, or modified Z alone because it is robust to the outlier itself. Z-score is weakest on small samples because the outlier inflates the SD.

## Small samples
With fewer than four points no detector is run. With four to nine points the Z threshold is lowered to 2.5 because one extreme value inflates the standard deviation and hides itself; the modified Z with MAD is the primary signal there.
If every value is identical the MAD and SD are zero and nothing can be flagged; say that explicitly rather than reporting an empty list without comment.
