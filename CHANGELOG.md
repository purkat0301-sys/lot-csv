# Changelog

## 0.1.0 - 2026-12-01

- Lot and expiry checks: expired, short-dated, missing lot or expiry, manufacture date after expiry, duplicate sku+lot.
- `--today`, `--warn-days` (default 30), `--strict`, `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
