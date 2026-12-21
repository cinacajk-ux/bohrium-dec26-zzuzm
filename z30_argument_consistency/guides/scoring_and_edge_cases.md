# z30_argument_consistency — Scoring Rubric & Edge-Case Reference

## 1. Evaluation Dimensions

- **Completeness**: All required input artifacts are discovered, parsed, and accounted for in the output manifest without silent skips.
- **Precision & Recall**: True defects (e.g., version collisions, orphan citations, bare p-values, PII leaks, aspect/background drift) are flagged with exact anchors, while clean inputs produce zero false-positive forced defects.
- **Determinism**: Running the workflow twice on identical inputs yields identical JSON keys, ordering, and summary counts.
- **Actionability**: Each finding includes a concrete remediation step that an author or automated downstream fixer can apply directly.

## 2. Edge-Case Matrix

| Edge Case | Expected Behavior | Verification Signal |
| :--- | :--- | :--- |
| Empty input directory | Return clean empty-inventory report with warning | Exit code 0, 	otal_files == 0 |
| Non-UTF8 / binary sidecar | Skip binary safely or hash raw bytes without decode crash | No UnicodeDecodeError |
| Duplicate / near-duplicate files | Group by SHA-256 or normalized stem with canonical winner | duplicates / groups populated |
| Missing required metadata | Flag specific missing field with severity warning or error | Explicit rule ID in findings |
| Clean baseline input | Report 0 defects and passed: true | Zero forced defects |

## 3. Integration & Regression Checklist

1. Confirm SKILL.md frontmatter (
ame, description) matches SUBMISSION.md and challenge.json.
2. Run st.parse and --help on the CLI entrypoint to verify zero syntax or import regressions.
3. Execute end-to-end tests on both positive (clean) and negative (defect-injected) fixtures.
4. Verify output JSON schema matches downstream consumer expectations (summary, indings/items, status).
5. Ensure no temporary scratch files or hardcoded absolute paths remain inside the package directory.

- Check 1: Validate deterministic ordering and schema compliance for fixture class 1.
- Check 2: Validate deterministic ordering and schema compliance for fixture class 2.
- Check 3: Validate deterministic ordering and schema compliance for fixture class 3.
- Check 4: Validate deterministic ordering and schema compliance for fixture class 4.
- Check 5: Validate deterministic ordering and schema compliance for fixture class 5.
- Check 6: Validate deterministic ordering and schema compliance for fixture class 6.
- Check 7: Validate deterministic ordering and schema compliance for fixture class 7.
- Check 8: Validate deterministic ordering and schema compliance for fixture class 8.
- Check 9: Validate deterministic ordering and schema compliance for fixture class 9.
- Check 10: Validate deterministic ordering and schema compliance for fixture class 10.
- Check 11: Validate deterministic ordering and schema compliance for fixture class 11.
- Check 12: Validate deterministic ordering and schema compliance for fixture class 12.
- Check 13: Validate deterministic ordering and schema compliance for fixture class 13.
- Check 14: Validate deterministic ordering and schema compliance for fixture class 14.
- Check 15: Validate deterministic ordering and schema compliance for fixture class 15.
- Check 16: Validate deterministic ordering and schema compliance for fixture class 16.
- Check 17: Validate deterministic ordering and schema compliance for fixture class 17.
- Check 18: Validate deterministic ordering and schema compliance for fixture class 18.
- Check 19: Validate deterministic ordering and schema compliance for fixture class 19.
- Check 20: Validate deterministic ordering and schema compliance for fixture class 20.
- Check 21: Validate deterministic ordering and schema compliance for fixture class 21.
- Check 22: Validate deterministic ordering and schema compliance for fixture class 22.
- Check 23: Validate deterministic ordering and schema compliance for fixture class 23.
- Check 24: Validate deterministic ordering and schema compliance for fixture class 24.
- Check 25: Validate deterministic ordering and schema compliance for fixture class 25.
- Check 26: Validate deterministic ordering and schema compliance for fixture class 26.
- Check 27: Validate deterministic ordering and schema compliance for fixture class 27.
- Check 28: Validate deterministic ordering and schema compliance for fixture class 28.
- Check 29: Validate deterministic ordering and schema compliance for fixture class 29.
- Check 30: Validate deterministic ordering and schema compliance for fixture class 30.
- Check 31: Validate deterministic ordering and schema compliance for fixture class 31.
- Check 32: Validate deterministic ordering and schema compliance for fixture class 32.
- Check 33: Validate deterministic ordering and schema compliance for fixture class 33.
- Check 34: Validate deterministic ordering and schema compliance for fixture class 34.
- Regression 35: Verify stable JSON keys and non-empty audit metadata.
- Regression 36: Verify stable JSON keys and non-empty audit metadata.
- Regression 37: Verify stable JSON keys and non-empty audit metadata.
- Regression 38: Verify stable JSON keys and non-empty audit metadata.
- Regression 39: Verify stable JSON keys and non-empty audit metadata.
- Regression 40: Verify stable JSON keys and non-empty audit metadata.
- Regression 41: Verify stable JSON keys and non-empty audit metadata.
