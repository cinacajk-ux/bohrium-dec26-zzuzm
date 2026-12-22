"""Academic compliance audit engine: IRB/ethics, COPE/ICMJE authorship, COI, and data availability."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class AcademicCompliancePipeline:
    """OOP academic ethics & publication-compliance auditor."""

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

    def run_compliance(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        checks = {
            "irb_ethics_approved": bool(case_data.get("irb_approved", True)),
            "coi_disclosed": bool(case_data.get("coi_disclosed", True)),
            "authorship_icmje": bool(case_data.get("icmje_met", True)),
            "data_code_available": bool(case_data.get("data_available", True)),
        }
        blockers = [k for k, ok in checks.items() if not ok]
        if case_data.get("plagiarism_flag") or case_data.get("image_manipulation_flag"):
            verdict = "major_ethics_blocker"
        elif blockers:
            verdict = "minor_disclosure_gap"
        else:
            verdict = "compliant"
        return {"case_id": case_data.get("case_id", ""), "status": "ok", "checks": checks, "gaps": blockers, "verdict": verdict}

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
        out = AcademicCompliancePipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = AcademicCompliancePipeline(pathlib.Path(args.input_dir)).run_compliance()
    else:
        out = AcademicCompliancePipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
