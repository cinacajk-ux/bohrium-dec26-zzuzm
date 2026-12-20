# Bohrium AI Product Challenge (Dec 2026) — zzu-zm

45 independent scientific agent skills (`z01`–`z45`) built with a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py` `scan|run|verify`).

## Verification
- `run_zzuzm_45_e2e.py`: **45/45 PASS**
- `verify_all_submissions.py`: **102/102 PASS** (`yaml.safe_load` + Harbor text-only compliance)

## Skill Index (45 Tasks)
| Package | Entry | Architecture |
| :--- | :--- | :--- |
| `z01_data_cleaning` | [SKILL.md](./z01_data_cleaning/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z02_stat_analysis` | [SKILL.md](./z02_stat_analysis/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z03_data_viz` | [SKILL.md](./z03_data_viz/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z04_multistep_data_agent` | [SKILL.md](./z04_multistep_data_agent/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z05_exp_anomaly_interp` | [SKILL.md](./z05_exp_anomaly_interp/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z06_lit_data_standardize` | [SKILL.md](./z06_lit_data_standardize/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z07_formula_math_reasoning` | [SKILL.md](./z07_formula_math_reasoning/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z08_paper_repro_verify` | [SKILL.md](./z08_paper_repro_verify/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z09_exp_param_optim` | [SKILL.md](./z09_exp_param_optim/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z10_exp_protocol_design` | [SKILL.md](./z10_exp_protocol_design/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z11_exp_feasibility_eval` | [SKILL.md](./z11_exp_feasibility_eval/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z12_multi_db_search` | [SKILL.md](./z12_multi_db_search/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z13_latest_lit_tracking` | [SKILL.md](./z13_latest_lit_tracking/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z14_lit_screen_rank` | [SKILL.md](./z14_lit_screen_rank/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z15_search_coverage_audit` | [SKILL.md](./z15_search_coverage_audit/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z16_patent_tech_search` | [SKILL.md](./z16_patent_tech_search/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z17_lit_quality_eval` | [SKILL.md](./z17_lit_quality_eval/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z18_multidoc_compare` | [SKILL.md](./z18_multidoc_compare/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z19_systematic_review` | [SKILL.md](./z19_systematic_review/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z20_deep_research_synth` | [SKILL.md](./z20_deep_research_synth/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z21_topic_novelty_eval` | [SKILL.md](./z21_topic_novelty_eval/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z22_frontier_trend_analysis` | [SKILL.md](./z22_frontier_trend_analysis/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z23_file_ingest_version` | [SKILL.md](./z23_file_ingest_version/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z24_classify_name_dedup` | [SKILL.md](./z24_classify_name_dedup/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z25_annotation_organize` | [SKILL.md](./z25_annotation_organize/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z26_source_linked_qa` | [SKILL.md](./z26_source_linked_qa/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z27_nanopublications` | [SKILL.md](./z27_nanopublications/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z28_lit_knowledge_graph` | [SKILL.md](./z28_lit_knowledge_graph/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z29_sci_figure_interp` | [SKILL.md](./z29_sci_figure_interp/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z30_argument_consistency` | [SKILL.md](./z30_argument_consistency/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z31_method_stat_review` | [SKILL.md](./z31_method_stat_review/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z32_citation_fact_audit` | [SKILL.md](./z32_citation_fact_audit/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z33_academic_compliance` | [SKILL.md](./z33_academic_compliance/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z34_paper_writing_from_mat` | [SKILL.md](./z34_paper_writing_from_mat/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z35_remove_defensive_hedge` | [SKILL.md](./z35_remove_defensive_hedge/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z36_discussion_hedge_prevent` | [SKILL.md](./z36_discussion_hedge_prevent/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z37_bilingual_terminology` | [SKILL.md](./z37_bilingual_terminology/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z38_ai_context_judge` | [SKILL.md](./z38_ai_context_judge/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z39_ai_faithful_rewrite` | [SKILL.md](./z39_ai_faithful_rewrite/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z40_writing_boundary_switch` | [SKILL.md](./z40_writing_boundary_switch/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z41_series_style_unify` | [SKILL.md](./z41_series_style_unify/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z42_diagram_arrow_layout` | [SKILL.md](./z42_diagram_arrow_layout/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z43_local_edit_version_guard` | [SKILL.md](./z43_local_edit_version_guard/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z44_fig_text_bilingual_fix` | [SKILL.md](./z44_fig_text_bilingual_fix/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
| `z45_curve_digitize_redraw` | [SKILL.md](./z45_curve_digitize_redraw/SKILL.md) | `tools/pipeline.py` + `config/rules.yaml` |
