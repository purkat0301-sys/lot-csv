import json
from pathlib import Path
from lot_csv.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    assert main([str(EX / "lots-clean.csv"), "--today", "2026-12-01"]) == 0


def test_messy(capsys):
    assert main([str(EX / "lots.csv"), "--today", "2026-12-01", "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["summary"]["errors"] >= 1
    assert data["summary"]["today"] == "2026-12-01"


def test_missing():
    assert main(["/no/lots.csv", "--today", "2026-12-01"]) == 2
