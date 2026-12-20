---
name: zzu-diagram-arrow-layout
description: "Rule-engine workflow for correcting arrow direction and re-flowing scientific relationship diagrams with the image-editing model, a numbered edge checklist and a per-arrow visual QA loop."
---

# 关系图的箭头校正与版面重排 (`zzu-diagram-arrow-layout` / `challenge-1233bebf`)

## 0. What this skill is for
Scientific flow charts, framework figures and mechanism sketches are read through two things: **which node an arrow starts from and ends at**, and **whether the page is legible after the layout changes**.
A bare agent typically fixes one arrow, silently flips another, drops a node while re-flowing a landscape figure into portrait, or hands back a hand-drawn SVG instead of the edited picture.
This skill turns the task into a rule-driven pipeline: a deterministic audit of the given relations, a compiled prompt for the image-editing model, and a strict arrow-by-arrow inspection of the model output.

The four grading axes of the challenge map directly onto the rules below:

| Grading axis | Rule that protects it |
| :--- | :--- |
| Arrow connections and directions match the given relations | R1 edge table, R4 per-edge visual QA |
| Nodes / labels / lines are clear and readable | R3 layered layout, R5 whitespace rule |
| Content complete and layout meets the target page | R2 verbatim node lock, R3 orientation rule |
| Edited picture is directly usable | R6 deliver the real raster, never a wireframe |

## 1. Files in this package
- `config/rules.yaml` : machine-readable rules (loaded by the pipeline).
- `config/arrow_topology_rules.md` : how to read an edge list and which anomalies to flag.
- `config/reflow_prompt_cookbook.md` : prompt skeletons for portrait / landscape re-layout and for regeneration after a failed QA round.
- `tools/pipeline.py` : `scan`, `run`, `verify` sub-commands (standard library + Pillow).

## 2. Stage A - discover the task (always first)
1. Read `/input/task.md` and `/input/case.json`. Note `output_contract.required_fields`, the target layout (`target_layout` / `orientation`) and the list of nodes and relations.
2. Open `environment/resources.yaml` and find the **image generation / image editing** tool or model that the container exposes. The final deliverable must come from it.
3. Look at every input picture yourself. Write down, in your own words, what the current arrows say. Compare with the *required* relations: that difference is the work to be done.
4. Run the scanner:
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
It lists files and, for every raster, width, height, aspect ratio and orientation.

## 3. Stage B - rules (R1 to R6)
**R1 Edge table.** Build `[E1: Source -> Target (label)]` for every required relation, in the order given. This table is the single source of truth. Never infer an arrow from the picture alone.

**R2 Verbatim node lock.** Copy every node label exactly (case, units, Greek letters, subscripts). Do not paraphrase, abbreviate or translate unless the case asks for it. The edited figure must contain all nodes and no extra ones.

**R3 Layered layout.** Let the audit assign a layer to each node (sources on layer 0, then one layer per dependency step). For a portrait target place layers top to bottom; for landscape place them left to right. Nodes of the same layer share a row/column. Wrap long labels onto two lines instead of shrinking the font below a readable size.

**R4 Per-edge visual QA.** After the image-editing model returns a picture, look at it and tick every `E<k>`: the arrowhead sits on the **target** side, the tail touches the **source** box, the line does not pass through a third box. A single wrong arrow fails the round.

**R5 Whitespace rule.** Keep roughly 12 px or more between text and borders, no crossing labels, no arrow running through text. If a crossing is unavoidable, route the arrow around a box rather than through it.

**R6 Real raster deliverable.** The image-editing model's picture (PNG/JPG) is the deliverable. Never place a self-drawn SVG, a mock-up or the untouched input in `/app/output/` as if it were the result.

## 4. Stage C - run the engine
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
What it does (standard library, no network):
1. `audit_directed_graph` reports self loops, duplicate edges, bidirectional pairs, orphan nodes, endpoints that are not declared nodes, nodes inside cycles and the layer of each node.
2. `recommend_orientation` picks portrait when there are four or more layers, otherwise landscape, unless the case fixes it.
3. `compile_edit_prompt` writes `/app/work/arrow_edit_prompt.txt` and `/app/work/edge_checklist.json`.
Read `graph_audit` first. A self loop or a duplicate edge in the *input relations* is usually a data problem that must be mentioned in the notes, not silently "fixed".

## 5. Stage D - call the image-editing model and iterate (max 3 rounds)
1. Pass the original picture, the compiled prompt and the target orientation to the tool found in `environment/resources.yaml`.
2. Inspect the result against `edge_checklist.json` (rule R4).
3. If something is wrong, regenerate with a **targeted** correction, for example: "Arrow E3 must point from B to C. It currently points from C to B. Do not change anything else." Keep the other satisfied edges in the prompt so they stay fixed.
4. Stop when all edges, all labels and the layout pass, or after 3 rounds; in the latter case deliver the best version and state the remaining defect honestly (`status: partial`).

## 6. Stage E - deliver and verify
- Save the final picture to the path demanded by `output_contract`.
- Write `/app/output/result.json` with the exact `case_id`, `status`, a short modification log (what was corrected, which edges were re-pointed) and `limitations`.
- Verify (the optional `--image` also checks resolution and orientation):
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --image /app/output/<figure>.png --orientation portrait --out /app/work/verify.json
```
`"passed": true` is required.

## 7. Failure-mode matrix
| Situation | What to do |
| :--- | :--- |
| Landscape figure must become portrait and labels crowd | Re-layer top to bottom, wrap labels to two lines, increase vertical spacing |
| Model reverses one arrow | Regenerate with an explicit negative statement for that edge only |
| Model drops or renames a node | Re-send the verbatim node list and say "all N nodes must remain" |
| Input relations contain a self loop or a duplicate | Keep the relation as given, mention it in `limitations` |
| Picture is small (< 600 px) | Ask the model for a larger canvas; low resolution is reported by `verify` |
| Image-editing tool unavailable | Say so in `status` and `limitations`; do not fake a picture |

## 8. Honesty contract
No invented relations, no unverified claims such as "all arrows checked" - only tick an edge after you looked at it. State what was and was not done.
