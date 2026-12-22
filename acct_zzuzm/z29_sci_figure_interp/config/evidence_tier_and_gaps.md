# 3-Tier Evidence Labeling & Missing-Visual-Gap Protocol

## 1. Mandatory 3-Tier Evidence Labels
Every extracted datum, comparison, or trend statement MUST be assigned one of:
1. **`图中直接可读`**: Directly observable from axis ticks, data labels, table cells, or explicit scale bars without extrapolation.
2. **`合理推断`**: Scientifically bounded inference combining directly read trends with standard domain relationships (e.g., steeper slope indicating higher Tafel kinetics when axes are verified).
3. **`无法确定`**: Information that cannot be verified due to missing figure images, occluded curves, missing scale bars, or absent error definitions.

## 2. Missing-Visual-Gap Rule (Organization Revision v2)
- Many cases include captions or text mentioning supplementary or additional figures (e.g., Fig. 2, Fig. S1) for which no image file is supplied in `/input`.
- Do NOT invent data for those figures, and do NOT treat them as hidden tasks to reconstruct.
- List every such unprovided figure in `missing_visual_gaps` with its referenced ID and caption snippet, and mark any dependent question as `无法确定`.

## 3. Table Extraction Protocol
- Parse ALL provided `.csv`, `.tsv`, `.json`, and Markdown tables verbatim.
- Preserve column headers, units in parentheses, `±` uncertainty strings, and sample sizes (`n=`).
