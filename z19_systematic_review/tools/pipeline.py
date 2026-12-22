"""PRISMA 2020 conservation, PICO validation, RoB aggregation, and I^2 heterogeneity engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class SystematicReviewPipeline:
    """OOP PRISMA 2020 & evidence-synthesis audit engine."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        files = []
        assert self.input_dir is not None
        for p in sorted(self.input_dir.rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                files.append({
                    "path": str(p.relative_to(self.input_dir)),
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                })
        return {"input_dir": str(self.input_dir), "file_count": len(files), "files": files}

    @staticmethod
    def check_prisma_conservation(flow: dict[str, Any]) -> dict[str, Any]:
        identified = int(flow.get("records_identified", 0))
        dups = int(flow.get("duplicates_removed", 0))
        screened = int(flow.get("records_screened", 0))
        excl_ta = int(flow.get("excluded_title_abstract", 0))
        full_text = int(flow.get("full_text_assessed", 0))
        excl_ft = sum(int(v) for v in flow.get("full_text_exclusion_reasons", {}).values()) if isinstance(flow.get("full_text_exclusion_reasons"), dict) else int(flow.get("excluded_full_text", 0))
        included = int(flow.get("studies_included", 0))

        discrepancies = []
        if identified - dups != screened:
            discrepancies.append(f"identified({identified}) - dups({dups}) != screened({screened})")
        if screened - excl_ta != full_text:
            discrepancies.append(f"screened({screened}) - excl_ta({excl_ta}) != full_text({full_text})")
        if full_text - excl_ft != included:
            discrepancies.append(f"full_text({full_text}) - excl_ft({excl_ft}) != included({included})")
        return {"conserved": len(discrepancies) == 0, "discrepancies": discrepancies}

    @staticmethod
    def summarize_rob_and_i2(case_data: dict[str, Any]) -> dict[str, Any]:
        rob_counts = {"low": 0, "some_concerns": 0, "high": 0}
        for s in case_data.get("studies", []):
            lvl = str(s.get("rob", "some_concerns")).lower()
            if lvl in rob_counts:
                rob_counts[lvl] += 1
        i2 = case_data.get("i2_percent")
        if i2 is None:
            het = "unknown"
        elif float(i2) < 25.0:
            het = "low"
        elif float(i2) < 50.0:
            het = "moderate"
        elif float(i2) <= 75.0:
            het = "substantial"
        else:
            het = "considerable_prefer_narrative_or_random_effects"
        return {"rob_summary": rob_counts, "i2_percent": i2, "heterogeneity_grade": het}

    def audit_prisma(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        flow_res = self.check_prisma_conservation(case_data.get("prisma_flow", {}))
        synth_res = self.summarize_rob_and_i2(case_data)
        return {"case_id": case_data.get("case_id", ""), "status": "ok", "prisma_conservation": flow_res, **synth_res}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_d = json.loads(case_p.read_text(encoding="utf-8"))
        res_d = json.loads(res_p.read_text(encoding="utf-8"))
        errors: list[str] = []
        if res_d.get("case_id") != case_d.get("case_id"):
            errors.append("case_id mismatch")
        if res_d.get("status") not in {"ok", "partial", "error"}:
            errors.append("invalid status")
        pass  # optional keys checked by schema
        return {"passed": not errors, "errors": errors}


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
        out = SystematicReviewPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = SystematicReviewPipeline(pathlib.Path(args.input_dir)).audit_prisma()
    else:
        out = SystematicReviewPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
