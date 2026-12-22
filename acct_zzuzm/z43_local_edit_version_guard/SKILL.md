---
name: zzu-local-edit-version-guard
description: "Rule-engine workflow for chained local edits of a scientific figure across versions, using keep-zone and edit-zone prompts, sequential chaining and a pixel-diff drift gate after every round."
---

# 局部修改与连续版本保护 (`zzu-local-edit-version-guard` / `challenge-0000dcf9`)

## 0. What this skill is for
In a real revision cycle a figure is edited several times: "make the second curve dashed", then "rename the legend entry", then "move the label". Every round must change **one thing** and leave the rest of the figure as it was, and later rounds must not undo earlier ones.
Generative image models love to redraw the whole picture; colours shift, a legend moves, a previous fix disappears. This skill makes the drift *measurable* and the chain *sequential*.

| Grading idea | Protection in this skill |
| :--- | :--- |
| The requested local change is really present | `edit_applied` check (changed pixels inside the edit box) |
| Everything else is unchanged | `drift_detected` check (changed pixels outside the edit box) |
| Earlier rounds survive later rounds | sequential chain + ledger, each round diffed against its predecessor |
| Every requested version is delivered | contract file list in `result.json` |

## 1. Files in this package
- `config/rules.yaml` : thresholds and the rule list.
- `config/version_chain_rules.md` : how to chain rounds, what to lock, how to phrase prompts.
- `config/pixel_drift_qa.md` : how to choose edit boxes, read the diff report and react to it.
- `tools/pipeline.py` : `scan`, `run`, `verify`, `diff-versions` (Pillow + numpy).

## 2. Stage A - discover
1. Read `/input/task.md`, `/input/case.json` (rounds, `output_contract`) and every input version (`v0` / `v1`).
2. Open `environment/resources.yaml` to find the image-editing tool. For raster figures the edited picture must come from it.
3. For each round write a two-line contract:
   - **Change**: the single requested modification.
   - **Lock**: everything that must remain identical (panels, axes, legend, colours, fonts, arrows, background).
4. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.

## 3. Stage B - compile prompts
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
This writes `/app/work/round_prompts.json`, one surgical prompt per round of the form
"Change ONLY <target>. Keep every other icon, colour, font, arrow, border, legend, axis and the background strictly identical. Do not regenerate from scratch and do not undo earlier edits."
Add the locked elements you wrote in Stage A. Prompts live in `/app/work/` only.

## 4. Stage C - the chained edit loop
For round k = 1, 2, ...:
1. Feed **version v(k-1) as it was delivered** (never the original v0 again) to the image-editing model with the round prompt.
2. Save the result as the k-th version file named by the contract.
3. Measure drift:
```bash
python3 tools/pipeline.py diff-versions --prev <v(k-1).png> --curr <v(k).png> --edit-box x0,y0,x1,y1 --out /app/work/diff_round_k.json
```
4. Read the report:
   - `drift_detected: true` means more than 2.5 % of the pixels outside the edit box changed. Regenerate with a stricter keep-zone sentence. Do not accept it.
   - `edit_applied: false` means almost nothing changed inside the box. The model ignored the request; rephrase and retry.
   - `size_changed: true` means the canvas dimension changed; ask for the same canvas size.
5. Look at the picture too. A numeric pass does not replace reading the label that should have changed.
6. Only then move on to round k+1.

## 5. Stage D - choose edit boxes sensibly
- Draw the box around the **object being edited plus a small margin** (about 8-16 px), not around half the figure.
- If a round touches two separate places, give two boxes (`--edit-box` is repeatable).
- If you do not know pixel coordinates, estimate them from the picture size reported by `scan` and refine after looking at the diff.

## 6. Stage E - deliver and verify
- Save every required version file (for example `v1`, `v2`, `v3`) exactly where the contract says.
- Write `/app/output/result.json`: `case_id`, `status`, a change ledger (round, change, box, outside/inside percentages) and `limitations`.
- Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` and require `"passed": true`.

## 7. Guardrails
- NEVER regenerate the whole figure from scratch.
- NEVER revert round 1 while doing round 2 or 3; the later prompt must mention the earlier change as locked.
- NEVER deliver an SVG mock-up or the untouched input in place of the edited picture.
- Report drift honestly: if you could not get below the threshold, say so.

## 8. Failure-mode matrix
| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Colours or fonts differ elsewhere | model re-rendered the page | add "keep every other colour/font identical"; shrink the edit target |
| Earlier edit vanished | prompt did not list it as locked | add it to the lock list explicitly |
| Nothing changed | instruction too vague | name the object, the property and the new value |
| Canvas size changed | model chose a new aspect | request the original width and height |

## 9. Worked example (three-round case)
Input: `v0.png` (a 1200x800 dose-response figure with two curves, a legend and an inset).
- Round 1 - "change curve 2 from solid to dashed". Lock: legend text, axes, inset, curve 1, colours. Edit box around curve 2 (x 80-1150, y 220-520). Result report: `outside_changed_pct 0.31`, `inside_changed_pct 4.2` -> accept.
- Round 2 - "rename legend entry Ctrl to Control". Base is **v1**. Lock: dashed curve 2 (explicitly named), axes, inset. Edit box around the legend (x 880-1150, y 60-170). Report: `outside 0.12`, `inside 11.0` -> accept.
- Round 3 - "move the inset label to the right". Base is **v2**. Lock: renamed legend, dashed curve 2. Report: outside 3.9 -> drift, regenerate with "keep legend text 'Control' and dashed curve unchanged"; second attempt outside 0.4 -> accept.
The ledger in `result.json` lists the three rounds with their numbers.

## 10. Checklist before finishing
1. Every version file demanded by the contract exists and has the same canvas size as its predecessor.
2. Each round has a diff report with `drift_detected: false` and `edit_applied: true`, or an honest note why not.
3. You looked at each picture and confirmed the requested change by eye.
4. Earlier rounds' changes are still visible in the last version.
5. `result.json` has the exact `case_id`, status, ledger and limitations; `verify` printed `passed: true`.
