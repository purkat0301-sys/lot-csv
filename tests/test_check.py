from datetime import date
from pathlib import Path
from lot_csv.check import audit, parse_date

EX = Path(__file__).resolve().parents[1] / "examples"
TODAY = date(2026, 12, 1)


def test_parse_date():
    assert parse_date("2026-12-01") == TODAY
    assert parse_date("2026-12-01T00:00:00") == TODAY
    assert parse_date("") is None


def test_clean():
    findings, _ = audit(EX / "lots-clean.csv", today=TODAY)
    assert findings == []


def test_messy():
    findings, _ = audit(EX / "lots.csv", today=TODAY, warn_days=30)
    codes = {f.code for f in findings}
    assert "expired" in codes
    assert "short-dated" in codes
    assert "missing-lot" in codes
    assert "mfg-after-expiry" in codes
