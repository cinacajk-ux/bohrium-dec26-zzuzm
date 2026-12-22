# Independent Claim Feature-Decomposition & FTO Matrix

## 1. All-Elements Rule
In patent infringement / FTO analysis, a granted independent claim blocks a product only if **all** essential claim elements are present (literally or by equivalents). Missing even one required element drops FTO risk from `high` to `low`/`medium`.

## 2. Legal Status Gate
| Legal Status | Coverage >= 0.80 | Coverage 0.50-0.79 | Coverage < 0.50 |
| :--- | :--- | :--- | :--- |
| `granted` | `high` | `medium` | `low` |
| `pending` | `medium` | `medium` | `low` |
| `expired` / `withdrawn` | `clear_expired` | `clear_expired` | `clear_expired` |
