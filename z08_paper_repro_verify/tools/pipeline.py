"""Paper reproduction audit engine: env lock, metric tolerance, and root-cause attribution."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class ReproPipeline:
    """OOP reproduction-verification engine."""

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
    def audit_env(case_data: dict[str, Any]) -> dict[str, Any]:
        env = case_data.get("environment", {})
        missing = []
        if not env.get("python_version") and not env.get("runtime"):
            missing.append("runtime_version")
        if not env.get("lockfile") and not env.get("dependencies"):
            missing.append("dependency_lock")
        if env.get("seed") is None:
            missing.append("random_seed")
        return {"env_complete": len(missing) == 0, "missing_controls": missing}

    @staticmethod
    def compare_metrics(metrics: list[dict[str, Any]], default_tol: float = 0.02) -> list[dict[str, Any]]:
        rows = []
        for m in metrics:
            name = str(m.get("name", "metric"))
            rep = m.get("reported")
            obs = m.get("reproduced")
            tol = float(m.get("tolerance", default_tol))
            if rep is None or obs is None:
                rows.append({"name": name, "reported": rep, "reproduced": obs, "within_tol": False, "status": "missing_value"})
                continue
            abs_diff = abs(float(obs) - float(rep))
            rel_diff = abs_diff / max(abs(float(rep)), 1e-12)
            rows.append({
                "name": name,
                "reported": float(rep),
                "reproduced": float(obs),
                "abs_diff": round(abs_diff, 6),
                "rel_diff_pct": round(rel_diff * 100.0, 4),
                "tolerance": tol,
                "within_tol": rel_diff <= tol,
                "status": "pass" if rel_diff <= tol else "drift",
            })
        return rows

    @staticmethod
    def classify_root_cause(env_ok: bool, metric_rows: list[dict[str, Any]], case_data: dict[str, Any]) -> str:
        if case_data.get("missing_data"):
            return "non_repro_missing_data"
        if case_data.get("code_error"):
            return "non_repro_code_bug"
        if not metric_rows:
            return "non_repro_missing_data"
        passed = sum(1 for r in metric_rows if r.get("within_tol"))
        if passed == len(metric_rows):
            return "full_repro"
        if passed > 0:
            return "partial_repro_minor_drift"
        return "non_repro_env_mismatch" if not env_ok else "non_repro_code_bug"

    def execute_candidates(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        env_audit = self.audit_env(case_data)
        metric_rows = self.compare_metrics(case_data.get("metrics", []))
        verdict = self.classify_root_cause(env_audit["env_complete"], metric_rows, case_data)
        return {
            "case_id": case_data.get("case_id", ""),
            "status": "ok",
            "env_audit": env_audit,
            "metric_comparison": metric_rows,
            "verdict": verdict,
        }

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
        out = ReproPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = ReproPipeline(pathlib.Path(args.input_dir)).execute_candidates()
    else:
        out = ReproPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
