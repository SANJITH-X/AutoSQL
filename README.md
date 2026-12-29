<div align="center">

# ⚡ AutoSQL

**An autonomous SQL query optimizer modeled on the locked-evaluator ratchet pattern.**

[![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Pytest](https://img.shields.io/badge/Tested_with-pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

*Modeled on Andrej Karpathy's [`autoresearch`](https://github.com/karpathy/autoresearch) three-file ratchet pattern: one mutable target, one locked evaluator, and a strict keep-or-revert loop.*

</div>

---

## 🎯 Overview

AutoSQL tests iterative SQL query optimization against a deterministic SQLite workload without risking silent regressions.

1. A reproducible 200,000-row SQLite e-commerce database is seeded once (`setup_db.py`).
2. Ground-truth output from the unoptimized baseline query is frozen in `golden.json`.
3. Only `target.sql` is modified during optimization.
4. `eval.py` benchmarks each candidate rewrite and verifies row-for-row equivalence against `golden.json`. Any mismatch or latency regression is reverted.

---

## 📊 Benchmark Progression

| Iteration | Optimization Applied | Median Latency | Speedup vs Baseline | Visual Profile | Status |
| :---: | :--- | :---: | :---: | :--- | :---: |
| `0` | Baseline query (correlated subquery + `strftime`) | `2,208.10 ms` | `1.0x` | `████████████████████` | Baseline |
| `1` | Replace correlated subquery with `COUNT(o.id)` | `169.49 ms` | `13.0x` | `██░░░░░░░░░░░░░░░░░░` | ✅ PASS |
| `2` | Replace `strftime` with sargable date range | `125.19 ms` | `17.6x` | `█░░░░░░░░░░░░░░░░░░░` | ✅ PASS |
| `3` | Pre-aggregate orders in a CTE before joining customers | `92.20 ms` | `23.9x` | `█░░░░░░░░░░░░░░░░░░░` | ✅ PASS |
| `4` | Add covering index `idx_orders_completed_2026` | `[XX.XX ms]` | `[XX.Xx]` | `░░░░░░░░░░░░░░░░░░░░` | ✅ PASS |

```mermaid
xychart-beta
    title "Median Latency Drop Across Iterations (ms)"
    x-axis ["Iter 0 (Baseline)", "Iter 1", "Iter 2", "Iter 3"]
    y-axis "Latency (ms)" 0 --> 2400
    bar [2208.10, 169.49, 125.19, 92.20]
    line [2208.10, 169.49, 125.19, 92.20]
```

---

## 🔁 The Ratchet Loop

```mermaid
flowchart TD
    A[📜 program.md<br/>Optimization Rules] --> B[✏️ Edit target.sql<br/>Mutable Query]
    B --> C[🔒 Run eval.py<br/>Locked Evaluator]
    C --> D{Output == golden.json?}
    D -- ❌ No --> E[↩️ Revert<br/>Correctness Failure]
    D -- ✅ Yes --> F{Faster than Best?}
    F -- ❌ No --> G[↩️ Revert<br/>No Speedup]
    F -- ✅ Yes --> H[✅ Keep & Commit<br/>New Baseline]
    E --> B
    G --> B
    H --> B
```

---

## 📂 Project Architecture

| File / Directory | Role | Mutable? |
| :--- | :--- | :---: |
| `setup_db.py` | Seeds the reproducible 200k-row synthetic e-commerce SQLite database (`random.seed(42)`) using batched `executemany()` inserts. | 🔒 Locked |
| `target.sql` | The SQL query under optimization, starting with intentional anti-patterns and deterministic `ORDER BY` tie-breakers. | ✏️ **Mutable** |
| `eval.py` | Locked benchmark and correctness harness. Runs `target.sql`, validates exact equivalence against `golden.json`, and logs median latency. | 🔒 Locked |
| `golden.json` | Frozen ground-truth result set from the baseline query. | 🔒 Locked |
| `program.md` | Constraints and iteration rules for the optimization loop. | 🔒 Locked |
| `tests/` | `pytest` regression suite covering DB seeding, evaluator guardrails, and schema integrity. | 🔒 Locked |

---

## 🔎 Technical Details

<details>
<summary><b>🗄️ Synthetic E-Commerce Schema</b></summary>
<br>

- **Reproducibility:** Fixed `random.seed(42)` produces identical row distributions across environments.
- **Scale:** ~200,000 rows inserted via batched `executemany()` transactions.
- **Tables:** `customers`, `products`, and `orders` with skewed distributions and no pre-baked indexes on baseline setup.
- **Determinism:** Explicit `ORDER BY` tie-breakers ensure `golden.json` comparisons are strictly deterministic.

</details>

<details>
<summary><b>🛡️ Guardrails & Testing</b></summary>
<br>

- **Zero-Regression Check:** Every rewrite must match `golden.json` row-for-row. Any ordering or value discrepancy fails the run.
- **Type-Annotated Python:** Core scripts use Python type annotations.
- **Regression Suite:** `pytest` validates database generation, golden-output matching, and evaluator behavior.

</details>

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone [https://github.com/SANJITH-X/autosql.git](https://github.com/SANJITH-X/autosql.git)
cd autosql

# 2. Generate the deterministic SQLite database & golden ground truth
python setup_db.py

# 3. Run the locked evaluator against target.sql
python eval.py

# 4. Run the pytest regression suite
pytest -v
```

---

## 🛠️ Tech Stack

- **Language:** Python 3.13+
- **Database:** SQLite (`sqlite3`)
- **Testing:** `pytest`
