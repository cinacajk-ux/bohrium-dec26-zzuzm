"""Literature data standardization engine: SI unit conversion, condition alignment, and provenance."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class LitDataStandardizePipeline:
    """OOP SI unit normalizer and provenance-bound table standardizer."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        files = []
        assert self.input_dir is not None
        for p in sorted(self.input_dir.rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                files.append({"path": str(p.relative_to(self.input_dir)), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        return {"input_dir": str(self.input_dir), "file_count": len(files), "files": files}

    @staticmethod
    def to_si(val: float, unit: str) -> tuple[float, str, bool]:
        u = (unit or "").strip()
        if u in {"C", "degC", "°C"}:
            return round(val + 273.15, 4), "K", True
        if u == "ms":
            return round(val * 1e-3, 6), "s", True
        if u == "mg":
            return round(val * 1e-3, 6), "g", True
        if u in {"K", "s", "g", "m", "mol"}:
            return val, u, True
        return val, u, False

    def run_standardize(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        standardized, quarantine = [], []
        for r in case_data.get("rows", []):
            val = r.get("val")
            unit = str(r.get("unit", ""))
            if isinstance(val, (int, float)) and unit:
                si_v, si_u, ok = self.to_si(float(val), unit)
                entry = {"id": r.get("id"), "si_val": si_v, "si_unit": si_u, "source_doc": r.get("source_doc", "case.json")}
                (standardized if ok else quarantine).append(entry)
            else:
                standardized.append({"id": r.get("id"), "val": val, "source_doc": r.get("source_doc", "case.json")})
        return {"case_id": case_data.get("case_id", ""), "status": "ok", "standardized_count": len(standardized), "quarantined_count": len(quarantine), "rows": standardized, "quarantine": quarantine}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_d = json.loads(case_p.read_text(encoding="utf-8"))
        res_d = json.loads(res_p.read_text(encoding="utf-8"))
        errs = []
        if res_d.get("case_id") != case_d.get("case_id"):
            errs.append("case_id mismatch")
        if res_d.get("status") not in {"ok", "partial", "error"}:
            errs.append("invalid status")
        return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "scan":
        out = LitDataStandardizePipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitDataStandardizePipeline(pathlib.Path(args.input_dir)).run_standardize()
    else:
        out = LitDataStandardizePipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
