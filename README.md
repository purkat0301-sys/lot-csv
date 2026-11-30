> **Need to see which lots in a packing or inventory file are already expired, or about to be, before the goods go out? Start here.**
> lot-csv reads sku, lot and expiry columns, compares expiry with a date you give (or today), and flags missing lots, short-dated stock and a manufacture date that is after the expiry.

<div align="center">

# lot-csv

**Which lots are expired, short-dated, or missing a date?**

[![CI](https://github.com/purkat0301-sys/lot-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/lot-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="lot-csv reporting an expired lot, a short-dated lot, a missing lot number and a manufacture date after expiry" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A packing list can still carry a lot whose expiry has passed, or a date only a few days away that nobody noticed in a long column of ISO dates. lot-csv is a local check on that CSV, with a fixed `--today` so CI does not depend on the clock.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/lot-csv

lot-csv lots.csv
lot-csv lots.csv --today 2026-12-01 --warn-days 30
```

Default columns (with aliases): `sku`, `lot` / `batch`, `expiry` / `best_before`, optional `mfg` / `mfg_date`, optional `qty`. Dates must be `YYYY-MM-DD`.

## What it checks

| Code | Meaning |
|---|---|
| `expired` | Expiry is before `--today` (or the system date) |
| `short-dated` | Warning: expiry is on or before today plus `--warn-days` (default 30) |
| `missing-lot`, `missing-expiry` | A required cell is empty |
| `mfg-after-expiry` | The manufacture date is after the expiry |
| `bad-value`, `bad-qty` | A date is not `YYYY-MM-DD`, or qty is not positive |
| `duplicate-lot` | Warning: the same sku and lot already appeared |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/lot-csv
- run: lot-csv lots.csv --today 2026-12-01
```

## Limitations

- Only `YYYY-MM-DD` dates are accepted in 0.1.0 (a time suffix is ignored).
- "Short-dated" is a window you choose, not a legal shelf-life rule.
- Tested on made-up files, not on a live warehouse extract.

## Compared with other options

A GitHub search on 2026-12-01 found no dedicated lot-and-expiry CSV linter. ERP inventory screens do this inside their own ledgers; lot-csv is a local file check.

Related: [pack-csv](https://github.com/purkat0301-sys/pack-csv), [dim-csv](https://github.com/purkat0301-sys/dim-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
