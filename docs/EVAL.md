# How lot-csv was checked

Expiry comparisons are ordinary calendar dates. The tests and the CI example run fix `--today 2026-12-01` so the result does not depend on the machine clock.

- `examples/lots-clean.csv` has two lots expiring in 2027. CI requires a clean report.
- `examples/lots.csv` has an expired lot, a short-dated lot inside the 30-day window, a missing lot number, and a manufacture date after the expiry. CI diffs the full output.
- Dates must be `YYYY-MM-DD` (an optional time suffix is ignored). Other formats are reported as `bad-value`.

This is not a test against a live warehouse system.
