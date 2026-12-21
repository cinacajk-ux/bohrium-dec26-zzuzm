#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z26_source_linked_qa (challenge-80dd5ddc)."""
import argparse
import json
import pathlib
import re
from typing import Any


class SourceLinkedQAPipeline:
    """Matches questions against document paragraphs and flags insufficient_evidence."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def answer_questions(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        docs = case_obj.get("documents", [])
        answers = []
        for q in case_obj.get("questions", []):
            q_txt = str(q.get("text", ""))
            q_toks = {w for w in re.findall(r"[a-z0-9]+", q_txt.lower()) if len(w) > 2}
            best_score, best_doc = 0, None
            for d in docs:
                d_toks = set(re.findall(r"[a-z0-9]+", str(d.get("text", "")).lower()))
                ov = len(q_toks & d_toks)
                if ov > best_score:
                    best_score, best_doc = ov, d
            if best_score == 0 or best_doc is None:
                answers.append({"question_id": q.get("id", "Q?"), "answer_status": "insufficient_evidence", "backlink": None})
            else:
                answers.append({"question_id": q.get("id", "Q?"), "answer_status": "supported", "backlink": {"doc_id": best_doc.get("id"), "quote": best_doc.get("text", "")[:120]}})
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "answers": answers}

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
    ap = argparse.ArgumentParser(description="z26 source-linked QA pipeline")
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
        out = SourceLinkedQAPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = SourceLinkedQAPipeline(pathlib.Path(args.input_dir)).answer_questions()
    else:
        out = SourceLinkedQAPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
