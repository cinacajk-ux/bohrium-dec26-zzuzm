#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z14_lit_screen_rank (challenge-2dd1f64c)."""
import argparse
import json
import pathlib
from typing import Any


class LitScreenPipeline:
    """Screens all candidate papers against query facets and exclusion rules."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def screen_all(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        facets = [f.lower() for f in case_obj.get("query_facets", [])]
        excl_terms = [e.lower() for e in case_obj.get("exclude_terms", [])]
        papers = case_obj.get("papers", [])
        screened = []
        for p in papers:
            txt = f"{p.get('title', '')} {p.get('abstract', '')}".lower()
            hits = [f for f in facets if f in txt]
            excl_hits = [e for e in excl_terms if e in txt]
            if excl_hits:
                decision = "exclude"
                reason = f"matched_exclusion:{','.join(excl_hits)}"
            elif len(hits) == len(facets) and facets:
                decision = "include"
                reason = "all_facets_matched"
            else:
                decision = "needs_human_review"
                reason = "partial_or_unclear_facets"
            score = round(len(hits) / max(1, len(facets)), 3)
            screened.append({"id": p.get("id", ""), "score": score, "decision": decision, "reason": reason})
        screened.sort(key=lambda x: (-x["score"], x["decision"] != "include"))
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "total_papers": len(papers), "screened_count": len(screened), "screened": screened}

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
    ap = argparse.ArgumentParser(description="z14 literature screening & ranking pipeline")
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
        out = LitScreenPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitScreenPipeline(pathlib.Path(args.input_dir)).screen_all()
    else:
        out = LitScreenPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
