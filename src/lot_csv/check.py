"""Lot and expiry checks on an inventory or packing CSV."""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

ALIASES = {
    "sku": ("sku", "item", "item_code", "product", "part", "part_no"),
    "lot": ("lot", "lot_no", "lot_number", "batch", "batch_no", "batch_id"),
    "expiry": ("expiry", "expiry_date", "exp", "exp_date", "best_before", "use_by"),
    "mfg": ("mfg", "mfg_date", "manufactured", "production_date", "produced"),
    "qty": ("qty", "quantity", "units"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    sku: str
    message: str

    def line(self) -> str:
        who = self.sku or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$")


def parse_date(s: str | None) -> date | None:
    if s is None:
        return None
    t = str(s).strip()
    if t == "":
        return None
    m = ISO.match(t)
    if not m:
        raise ValueError(f"not an ISO date (YYYY-MM-DD): {s!r}")
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError as e:
        raise ValueError(f"not an ISO date (YYYY-MM-DD): {s!r}") from e


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...]) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def audit(
    path: Path,
    *,
    today: date | None = None,
    warn_days: int = 30,
) -> tuple[list[Finding], dict]:
    if warn_days < 0:
        raise ValueError("warn_days must be zero or positive")
    today = today or date.today()
    horizon = today + timedelta(days=warn_days)
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_sku = _col(headers, ALIASES["sku"])
        c_lot = _col(headers, ALIASES["lot"])
        c_exp = _col(headers, ALIASES["expiry"])
        c_mfg = _col(headers, ALIASES["mfg"])
        c_qty = _col(headers, ALIASES["qty"])
        if c_sku is None:
            raise ValueError(f"{path}: need a sku column")
        findings: list[Finding] = []
        rows = 0
        seen: dict[tuple[str, str], int] = {}
        for i, rec in enumerate(reader, start=1):
            sku = (rec.get(c_sku) or "").strip()
            if sku == "":
                continue
            rows += 1
            lot = (rec.get(c_lot) or "").strip() if c_lot else ""
            try:
                expiry = parse_date(rec.get(c_exp) if c_exp else None)
                mfg = parse_date(rec.get(c_mfg) if c_mfg else None)
                qty = _dec(rec.get(c_qty) if c_qty else None)
            except ValueError as e:
                findings.append(Finding("error", "bad-value", sku, f"row {i}: {e}"))
                continue
            if not lot:
                findings.append(Finding("error", "missing-lot", sku, f"row {i}: lot is empty"))
            if expiry is None:
                findings.append(Finding("error", "missing-expiry", sku, f"row {i}: expiry is empty"))
            if qty is not None and qty <= 0:
                findings.append(Finding("error", "bad-qty", sku, f"row {i}: qty must be positive"))
            if expiry is not None and expiry < today:
                findings.append(Finding("error", "expired", sku, f"row {i}: expiry {expiry.isoformat()} is before {today.isoformat()}"))
            elif expiry is not None and expiry <= horizon:
                findings.append(
                    Finding(
                        "warning",
                        "short-dated",
                        sku,
                        f"row {i}: expiry {expiry.isoformat()} is within {warn_days} day(s) of {today.isoformat()}",
                    )
                )
            if mfg is not None and expiry is not None and mfg > expiry:
                findings.append(
                    Finding("error", "mfg-after-expiry", sku, f"row {i}: manufactured {mfg.isoformat()} is after expiry {expiry.isoformat()}")
                )
            if lot:
                key = (sku, lot)
                if key in seen:
                    findings.append(
                        Finding("warning", "duplicate-lot", sku, f"row {i}: lot {lot} already on row {seen[key]}")
                    )
                else:
                    seen[key] = i
        summary = {
            "rows": rows,
            "today": today.isoformat(),
            "warn_days": warn_days,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
