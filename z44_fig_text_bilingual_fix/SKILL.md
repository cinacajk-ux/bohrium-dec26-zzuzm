---
name: zzu-fig-text-bilingual-fix
description: "Rule-engine workflow for correcting typos and producing exact Chinese, English or bilingual labels on raster scientific figures, with display-width, wrapping and symbol audits and a CJK visual QA loop."
---

# 文字修正与中英双语排版 (`zzu-fig-text-bilingual-fix` / `challenge-f2630d48`)

## 0. What this skill is for
Figure labels get corrupted in three ways: a typo or garbled glyph, a wrong symbol or unit (`um` instead of `μm`, `oC` instead of `°C`), and a language that does not match what the case requires. Turning short labels into long ones (or into Chinese-English pairs) also causes crowding.
The image-editing model is good at changing text but not at *checking* it. This skill supplies the check: an exact replacement table, a display-width audit, a symbol audit, a language lock and a label-by-label visual QA.

| Grading idea | Protection |
| :--- | :--- |
| Text, numbers, units and symbols exact | R1 replacement table, R3 symbol audit |
| Requested language version only | R2 language lock |
| Layout readable, no overlap | R4 width / wrap audit, R6 visual QA |
| Non-target graphics unchanged | R5 "edit text only" constraint |

## 1. Files in this package
- `config/rules.yaml` : thresholds (wrap ratio 1.45, wrap length 28) and rule list.
- `config/bilingual_typography_spec.md` : how to lay out Chinese, English and mixed labels.
- `config/cjk_symbol_qa.md` : glyph / symbol / unit checklist and the visual inspection protocol.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A - discover
1. Read `/input/task.md` and `/input/case.json`. Find the replacement rows (`replacements`, `text_replacements`, `labels` or a table in a document) and the required language (`target_language`: `zh`, `en` or `bilingual`).
2. Find the image-editing tool in `environment/resources.yaml`.
3. Look at the input picture and list every visible label, even those that are *not* to be changed.
4. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.

## 3. Stage B - rules
**R1 Replacement table.** Every change is a pair `original -> target` written exactly as the case gives it. No paraphrasing, no "improving" wording, no changing numbers.

**R2 Language lock.** Produce only the requested version. `zh` means Chinese labels only; `en` means English only; `bilingual` means each label carries both, in the order and format of the case. Do not output extra language versions.

**R3 Symbol and unit audit.** Greek letters, `μ`, `°C`, `±`, `×`, super/subscripts (`CO₂`, `m²`), arrows and percent signs in the original must reappear in the target unless the table says otherwise.

**R4 Width audit.** Chinese glyphs occupy about two Latin cells. The engine computes `expansion_ratio = width(target) / width(original)`. When the ratio is above 1.45 or the label is longer than 28 characters it sets `wrap_recommended`; plan a two-line label or a slightly smaller font, and keep the baseline aligned.

**R5 Text-only editing.** Tell the model to change labels only and to keep shapes, colours, arrows, axes, legend markers and the background texture untouched.

**R6 Visual QA.** After generation inspect the picture label by label against the table.

## 4. Stage C - run the engine
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
It writes `/app/work/label_audit_table.json` (one row per replacement with widths, ratio, wrap flag, detected language, symbols lost) and `/app/work/text_edit_prompt.txt`. Read the `issues` list: a lost symbol or a language violation must be fixed in the *table* before calling the model.

## 5. Stage D - edit and inspect (max 3 rounds)
1. Send the original picture and the prompt to the image-editing tool.
2. For every row verify: text exact, symbol present, language correct, no clipping, no overlap with graphics, CJK strokes crisp (no tofu boxes, no half-drawn characters).
3. Correct only the failing labels in the next round and restate that all other labels must stay.
4. After the third round deliver the best picture and describe what is still imperfect.

## 6. Stage E - deliver and verify
- Save the edited picture at the contract path. Write `/app/output/result.json` with `case_id`, `status`, the **label verification table** (each original, target, checked yes/no) and `limitations`.
- Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.

## 7. Failure-mode matrix
| Situation | Handling |
| :--- | :--- |
| ZH to EN label overflows its box | wrap to two lines or reduce font by 1-2 pt |
| Bilingual label too long | stack the two languages on two lines, same font family |
| Model draws garbled Chinese | regenerate asking for a plain sans-serif font and large clear strokes |
| Symbol turned into letters (`u` for `μ`) | spell the Unicode symbol in the prompt and verify in QA |
| Model also changed colours | repeat "edit text only"; shrink the instruction to the failing label |

## 8. Honesty contract
Do not claim a label was verified unless it was looked at. Do not output language versions the case did not ask for.

## 9. Worked example
Case: figure with labels `温度`, `浓度 (um)`, `产率 (oC)`; target language `bilingual`; replacements
`温度 -> 温度 Temperature`, `浓度 (um) -> 浓度 Concentration (μm)`, `产率 (oC) -> 产率 Yield (°C)`.
Engine output (abridged):
- row 1: width 4 -> 15, ratio 3.75, wrap recommended, language bilingual, ok.
- row 2: symbols in original `[]` (typo `um`), target has `μ`; accepted because the case supplies the corrected symbol.
- row 3: target has `°`; ok.
Decision: stack the Chinese and English parts on two lines for rows 1-3, keep the same font family, and tell the model to leave all other labels untouched.
QA after generation: all three rows ticked, the CJK strokes are sharp, `μm` and `°C` are real symbols, nothing overlaps the curve. Result log lists the three rows as checked.

## 10. Checklist before finishing
1. Replacement table copied verbatim from the case; no paraphrasing.
2. Only the requested language version was produced.
3. Every symbol of the original is still present in the target.
4. Wrap decisions follow the audit; no label overlaps a graphic.
5. Non-target labels and shapes unchanged.
6. `result.json` contains the label verification table and honest limitations; `verify` printed `passed: true`.
