# CJK and symbol QA checklist (z44)

## Per-label inspection (do this for every row of the replacement table)
1. Text equals the target string character by character.
2. Chinese strokes are complete and sharp; no placeholder squares, no merged strokes.
3. Symbols present: `μ`, `°`, `±`, `×`, `α β γ`, `→`, `%`.
4. Sub/superscripts: `CO₂`, `H₂O`, `m²`, `10⁻³` rendered as sub/superscripts, not as normal-size digits.
5. Units follow the number with the original spacing convention.
6. The label does not overlap any graphic and is not clipped at the canvas edge.
7. Neighbouring labels that were not in the table are unchanged.

## Typical model errors and fixes
| Error | Fix prompt |
| :--- | :--- |
| `um` instead of `μm` | "Write the micro sign as the Greek letter mu: μm" |
| Garbled Chinese | "Use a plain sans-serif Chinese font, large clear strokes, no stylisation" |
| Label moved far from its anchor | "Keep the label at its original position" |
| Extra English added to a Chinese-only figure | "Chinese only; remove all English text" |
| Background texture changed | "Edit text only; keep background and shapes identical" |

## Reporting
Add to `result.json` a table: row, original, target, checked (true/false), note. Mark a label `false` honestly if the final picture still has a defect.

## Language-Lock Examples
- `target_language: "zh"` -> Output Chinese labels only; do NOT add English subtitles.
- `target_language: "en"` -> Output English labels only; do NOT leave untranslated Chinese characters.
- `target_language: "bilingual"` -> Output both languages in the exact order specified by the case table.
- Always preserve SI units (`μm`, `°C`, `mg/mL`, `kJ/mol`) and chemical formulas (`CO₂`, `H₂O`) verbatim.
