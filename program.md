# AutoSQL Optimization Program

## Goal
Minimize median query latency of `target.sql` against `ecommerce.db` while keeping the output 100% identical to `golden.json`.

## Rules (The Ratchet)
1. **Only edit `target.sql`** (or add indexes in a separate controlled experiment if explicitly testing DDL changes—never alter `setup_db.py`, `eval.py`, or `golden.json`).
2. **One change per iteration.** Test a single hypothesis at a time so you know exactly what caused the speedup.
3. **Run `python eval.py` after every change.**
   - **PASS + faster:** Keep the change and log the new median latency below.
   - **FAIL or slower:** Revert `target.sql` immediately.
4. **Check the query plan.** Use `EXPLAIN QUERY PLAN` in SQLite to spot full table scans (`SCAN`) and correlated subqueries before guessing.

## Candidate Optimization Techniques
- Replace the correlated subquery (`completed_orders_2026`) with `COUNT(o.id)` directly in the main query.
- Replace non-sargable `strftime('%Y', o.order_date) = '2026'` with a date range (`o.order_date >= '2026-01-01' AND o.order_date < '2027-01-01'`).
- Pre-aggregate `orders` in a CTE before joining `customers` and `products`.
- Test targeted covering indexes (e.g., on `orders(status, order_date, customer_id, product_id, quantity)`).

## Experiment Log
| # | Change | Median (ms) | Status |
|---|--------|-------------|--------|
| 0 | Baseline (`target.sql` as seeded) | _fill from eval.py_ | Baseline |