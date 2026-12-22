#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z28_lit_knowledge_graph (product-arena-10-760d1a0b)."""
import argparse
import json
import pathlib
from typing import Any


class LitKnowledgeGraphPipeline:
    """Builds a dual-paper provenance-bound KG and runs >= 3 concrete queries."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def build_and_query(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        manifest_p = self.input_dir / "corpus-manifest.json"
        manifest = json.loads(manifest_p.read_text(encoding="utf-8")) if manifest_p.is_file() else {}

        papers = manifest.get("papers", case_obj.get("papers", []))
        triples = case_obj.get("triples", [])
        nodes: dict[str, set[str]] = {}
        for t in triples:
            nodes.setdefault(t.get("head", ""), set()).add(t.get("paper_id", "P1"))
            nodes.setdefault(t.get("tail", ""), set()).add(t.get("paper_id", "P1"))

        cross_concepts = [n for n, pids in nodes.items() if len(pids) >= 2]
        q1 = {"query": "query_neighbors", "result": [t for t in triples if t.get("head") == (triples[0].get("head") if triples else "")]}
        q2 = {"query": "query_cross_paper_concepts", "result": sorted(cross_concepts)}
        q3 = {"query": "query_paths", "result": [{"from": t.get("head"), "rel": t.get("rel"), "to": t.get("tail"), "paper_id": t.get("paper_id")} for t in triples[:5]]}

        return {
            "case_id": case_obj.get("case_id", "unknown"),
            "status": "ok",
            "paper_count": len(papers),
            "executed_queries": [q1, q2, q3],
            "non_merge_conflicts": case_obj.get("conflicts", []),
        }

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
    ap = argparse.ArgumentParser(description="z28 dual-paper knowledge graph pipeline")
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
        out = LitKnowledgeGraphPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitKnowledgeGraphPipeline(pathlib.Path(args.input_dir)).build_and_query()
    else:
        out = LitKnowledgeGraphPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
