# Native Multi-Sheet .xlsx & Trace Diagnostics

## 1. Stdlib .xlsx XML Parsing
`tools/pipeline.py` reads `xl/workbook.xml`, `xl/sharedStrings.xml`, and `xl/worksheets/sheet*.xml` via `zipfile` + `xml.etree.ElementTree`, requiring zero external Excel binaries.

## 2. Robust Outlier Detection (MAD & IQR)
- **Modified Z-score**: `M_i = 0.6745 * (x_i - median) / MAD`. Values with `|M_i| > 3.5` are flagged even when a single extreme outlier inflates the sample standard deviation.
- **IQR Fence**: `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
