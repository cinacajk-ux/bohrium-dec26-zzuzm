# CAGR, Burst Z-Score & Lifecycle Taxonomy

## 1. Formulas
- **CAGR**: `((C_end / C_start) ** (1 / (Y_end - Y_start))) - 1` for `Y_end > Y_start` and `C_start > 0`.
- **Burst Z-Score**: `(C_window - mu_prior) / sigma_prior` where `mu_prior` and `sigma_prior` are computed over preceding full years.

## 2. Worked Example (2021-2025)
| Topic | 2021 | 2022 | 2023 | 2024 | 2025 | CAGR | Label |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Agentic Tool Use | 4 | 9 | 18 | 31 | 48 | +86.1% | `accelerating` |
| Static Rule Grammars | 22 | 20 | 17 | 14 | 11 | -15.9% | `declining` |
| Symbolic-Neural Hybrids | 2 | 2 | 3 | 8 | 15 | +65.5% | `emerging` (`low_base_warning`) |
