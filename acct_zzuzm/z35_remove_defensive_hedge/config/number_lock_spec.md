# Numeric, Unit & Entity Token-Lock Specification

## 1. Token-Lock Invariant
Before and after editing, extract all numeric literals, SI units, statistical symbols (`p`, `r`, `R^2`, `CI`, `HR`, `OR`), and proper entity names. The multiset of locked tokens in the edited text must match the source text 100% unless an explicit unit conversion was requested.

## 2. Worked Example
- **Before**: *"It is worth noting that, although our study has various limitations, the model may possibly achieve an AUC of 0.84 (95% CI: 0.78-0.90) in patients >= 65 years."*
- **After**: *"The model achieves an AUC of 0.84 (95% CI: 0.78-0.90) in patients >= 65 years."*
