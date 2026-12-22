#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z10_exp_protocol_design (challenge-cf1995b5)."""
import argparse
import json
import pathlib
from collections import deque
from typing import Any


class ProtocolPipeline:
    """Audits 3 versioned protocols for controls, DAG acyclicity, and budget arithmetic."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    @staticmethod
    def has_cycle(steps: list[dict[str, Any]]) -> bool:
        graph = {s["id"]: list(s.get("deps", [])) for s in steps if "id" in s}
        state: dict[str, int] = {}

        def dfs(node: str) -> bool:
            st = state.get(node, 0)
            if st == 1:
                return True
            if st == 2:
                return False
            state[node] = 1
            for dep in graph.get(node, []):
                if dep in graph and dfs(dep):
                    return True
            state[node] = 2
            return False

        return any(dfs(nid) for nid in graph)

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def audit_protocols(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        max_budget = float(case_obj.get("contract", {}).get("max_budget", 1e9))
        req_ctrls = set(case_obj.get("required_controls", ["positive", "negative"]))
        audits = []
        for proto in case_obj.get("protocols", []):
            miss = sorted(req_ctrls - set(proto.get("controls", [])))
            steps = proto.get("steps", [])
            cyc = self.has_cycle(steps)
            cost = sum(float(s.get("cost", 0.0)) for s in steps)
            audits.append({
                "version": proto.get("version", "v?"),
                "missing_controls": miss,
                "has_cycle": cyc,
                "total_cost": round(cost, 2),
                "valid": len(miss) == 0 and not cyc and cost <= max_budget,
            })
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "protocol_audits": audits}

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
    ap = argparse.ArgumentParser(description="z10 protocol design pipeline")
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
        out = ProtocolPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = ProtocolPipeline(pathlib.Path(args.input_dir)).audit_protocols()
    else:
        out = ProtocolPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
