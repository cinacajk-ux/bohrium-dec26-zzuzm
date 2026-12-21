#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z21_topic_novelty_eval (challenge-041f89c5)."""
import argparse
import json
import pathlib
from typing import Any

FACETS = ("problem", "method", "dataset", "metric")


class TopicNoveltyPipeline:
    """Decomposes proposal facets into overlapping_facets vs novel_facets against corpus."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        """Inventory all files in input_dir."""
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files), "pipeline": "TopicNoveltyPipeline"}

    def evaluate_novelty(self) -> dict[str, Any]:
        """Compare proposal problem/method/dataset/metric facets against corpus."""
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        prop = case_obj.get("proposal", {})
        corpus = case_obj.get("corpus", [])
        overlapping, novel = [], []
        for f in FACETS:
            pval = str(prop.get(f, "")).strip().lower()
            if not pval:
                continue
            if any(str(doc.get(f, "")).strip().lower() == pval for doc in corpus):
                overlapping.append(f)
            else:
                novel.append(f)
        total_f = len(overlapping) + len(novel)
        ratio = round(len(novel) / total_f, 3) if total_f else 0.0
        overlap_docs = {f: [d.get("id", f"doc{i}") for i, d in enumerate(corpus, 1) if str(d.get(f, "")).strip().lower() == str(prop.get(f, "")).strip().lower()] for f in overlapping}
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "corpus_size": len(corpus), "novelty_ratio": ratio, "overlapping_facets": overlapping, "novel_facets": novel, "overlap_details": overlap_docs, "bounded_claim_note": "Novelty evaluated strictly against supplied corpus snapshot."}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        """Verify result.json against case_json contract."""
        case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
        if not res_obj.get("case_id"):
            errs.append("Missing case_id")
        if not res_obj.get("status"):
            errs.append("Missing status")
        return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z21 topic novelty evaluation pipeline")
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
        out = TopicNoveltyPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = TopicNoveltyPipeline(pathlib.Path(args.input_dir)).evaluate_novelty()
    else:
        out = TopicNoveltyPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
