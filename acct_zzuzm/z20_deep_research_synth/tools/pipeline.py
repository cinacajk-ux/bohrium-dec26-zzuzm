#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z20_deep_research_synth (agent-f8fb8bda)."""
import argparse
import json
import pathlib
from typing import Any


class DeepResearchPipeline:
    """Decomposes sub_questions and flags evidence_gap when no source_id supports a question."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def synthesize_matrix(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        matrix, gaps = [], []
        for q in case_obj.get("sub_questions", []):
            qid = q.get("id", "Q?")
            srcs = q.get("supporting_sources", [])
            has_gap = len(srcs) == 0
            if has_gap:
                gaps.append(qid)
            matrix.append({"id": qid, "sources": srcs, "evidence_gap": has_gap})
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "evidence_matrix": matrix, "evidence_gaps": gaps}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
        if not res_obj.get("case_id"):
            errs.append("Missing case_id")
        if not res_obj.get("status"):
            errs.append("Missing status")
        return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z20 deep research synthesis pipeline")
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
        out = DeepResearchPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = DeepResearchPipeline(pathlib.Path(args.input_dir)).synthesize_matrix()
    else:
        out = DeepResearchPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
