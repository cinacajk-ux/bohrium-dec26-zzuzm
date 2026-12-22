# SI Dimensional-Vector Algebra & Transcendental Purity

## 1. Seven-Component SI Basis
Every physical quantity is represented as an integer/rational exponent vector `[M, L, T, I, Theta, N, J]`:
- Mass (`kg`): `[1, 0, 0, 0, 0, 0, 0]`
- Length (`m`): `[0, 1, 0, 0, 0, 0, 0]`
- Time (`s`): `[0, 0, 1, 0, 0, 0, 0]`
- Current (`A`): `[0, 0, 0, 1, 0, 0, 0]`
- Temperature (`K`): `[0, 0, 0, 0, 1, 0, 0]`
- Amount (`mol`): `[0, 0, 0, 0, 0, 1, 0]`
- Luminous intensity (`cd`): `[0, 0, 0, 0, 0, 0, 1]`

## 2. Operator Rules
- **Multiplication / Division**: `dim(A * B) = dim(A) + dim(B)`; `dim(A / B) = dim(A) - dim(B)`.
- **Exponentiation**: `dim(A^k) = k * dim(A)`; `k` itself must be dimensionless.
- **Addition / Subtraction / Equality**: `dim(A) == dim(B)` component-wise. Any mismatch halts the derivation.
- **Differentiation / Integration**: `dim(dy/dx) = dim(y) - dim(x)`; `dim(integral y dx) = dim(y) + dim(x)`.

## 3. Transcendental & Special-Function Guard
Arguments to `exp`, `ln`, `log10`, `sin`, `cos`, `tan`, `sinh`, `cosh`, `erf`, and `Gamma` must reduce to `[0, 0, 0, 0, 0, 0, 0]`. When a problem writes `log(V / V0)`, the ratio `V / V0` is dimensionless; writing `log(V)` alone is a dimensional violation unless `V` is explicitly normalized.
