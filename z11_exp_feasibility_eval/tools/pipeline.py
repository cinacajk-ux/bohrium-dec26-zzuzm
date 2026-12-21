#!/usr/bin/env python3
"""Experiment Feasibility Evaluation engine for challenge-2e2c5820"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-2e2c5820"
PACKAGE = "z11_exp_feasibility_eval"


class InputBundle:
    """Loads case.json plus every text/CSV/JSON side file found under the input directory."""

    def __init__(self, input_dir: Path) -> None:
        self.dir = input_dir
        self.case: dict[str, Any] = {}
        self.texts: dict[str, str] = {}
        self.tables: dict[str, list[dict[str, str]]] = {}
        self.jsons: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if not self.dir.is_dir():
            return
        for p in sorted(self.dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(self.dir).as_posix()
            suffix = p.suffix.lower()
            try:
                if suffix == ".json":
                    obj = json.loads(p.read_text(encoding="utf-8"))
                    if p.name in ("case.json", "input.json") and isinstance(obj, dict) and not self.case:
                        self.case = obj
                    else:
                        self.jsons[rel] = obj
                elif suffix == ".csv":
                    with p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                        self.tables[rel] = list(csv.DictReader(fh))
                elif suffix in (".md", ".txt"):
                    self.texts[rel] = p.read_text(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                continue

    def all_text(self) -> str:
        parts = list(self.texts.values())
        for key in ("manuscript", "text", "draft", "content"):
            if isinstance(self.case.get(key), str):
                parts.append(self.case[key])
        return "\n".join(parts)


def _utilisation(used, cap):
    if used is None or not cap:
        return None, "not_assessed"
    ratio = used / cap
    return round(ratio, 3), ("pass" if ratio <= 0.9 else "risk" if ratio <= 1.0 else "fail")


class FeasibilityGateEngine:
    """Scores the six feasibility gates and derives a Go / Conditional-Go / No-Go verdict."""

    def __init__(self, plan: dict[str, Any]) -> None:
        self.plan = plan
        self.gates: dict[str, dict[str, Any]] = {}

    def equipment(self) -> None:
        rows = []
        for item in self.plan.get("equipment") or []:
            need = item.get("required_range") or item.get("required")
            have = item.get("available_range") or item.get("available")
            fits = (isinstance(need, (list, tuple)) and isinstance(have, (list, tuple)) and len(need) == 2
                    and len(have) == 2 and have[0] <= need[0] and need[1] <= have[1])
            rows.append({"name": item.get("name", "item"), "fits": bool(fits), "required": need, "available": have})
        if not rows:
            self.gates["equipment_range"] = {"score": None, "status": "not_assessed", "detail": []}
            return
        frac = sum(r["fits"] for r in rows) / len(rows)
        status = "pass" if frac == 1 else ("risk" if frac >= 0.5 else "fail")
        self.gates["equipment_range"] = {"score": round(frac, 3), "status": status, "detail": rows}

    def budget(self) -> None:
        reagents = self.plan.get("reagents") or []
        total = sum(float(r.get("cost", 0)) * float(r.get("qty", 1)) for r in reagents) if reagents else None
        ratio, status = _utilisation(total, self.plan.get("budget"))
        self.gates["reagent_cost_budget"] = {"score": ratio, "status": status,
                                             "detail": {"total_cost": total, "budget": self.plan.get("budget")}}

    def timeline(self) -> None:
        tl = self.plan.get("timeline") or {}
        ratio, status = _utilisation(tl.get("required_days"), tl.get("available_days"))
        need, have = tl.get("slots_needed"), tl.get("slots_available")
        if need is not None and have is not None and need > have:
            status = "fail"
        self.gates["timeline_booking_capacity"] = {"score": ratio, "status": status, "detail": tl}

    def power(self) -> None:
        d = self.plan.get("effect_size")
        n = self.plan.get("n_per_group") or self.plan.get("replicates") or self.plan.get("sample_size")
        if not d or not n:
            self.gates["statistical_power_replicates"] = {"score": None, "status": "not_assessed", "detail": {}}
            return
        need_n = math.ceil(2 * ((1.96 + 0.8416) / float(d)) ** 2)
        status = "pass" if n >= need_n else ("risk" if n >= 0.7 * need_n else "fail")
        self.gates["statistical_power_replicates"] = {
            "score": round(float(n) / need_n, 3), "status": status,
            "detail": {"required_n_per_group": need_n, "planned_n": n, "effect_size": d, "alpha": 0.05, "power": 0.8}}

    def controls(self) -> None:
        names = " ".join(str(c).lower() for c in (self.plan.get("controls") or []))
        if not names:
            self.gates["controls_confounders"] = {"score": None, "status": "not_assessed", "detail": {}}
            return
        has_pos = any(k in names for k in ("positive", "阳性", "reference standard"))
        has_neg = any(k in names for k in ("negative", "blank", "vehicle", "阴性", "空白"))
        score = (int(has_pos) + int(has_neg)) / 2
        self.gates["controls_confounders"] = {
            "score": score, "status": "pass" if score == 1 else "risk",
            "detail": {"positive_control": has_pos, "negative_control": has_neg}}

    def safety(self) -> None:
        safety = self.plan.get("safety") or {}
        hazards = [str(h).lower() for h in safety.get("hazards", [])]
        approvals = " ".join(str(a).lower() for a in safety.get("approvals", []))
        if not hazards:
            self.gates["safety_compliance"] = {"score": None, "status": "not_assessed", "detail": {}}
            return
        missing = [h for h in hazards if h not in approvals]
        self.gates["safety_compliance"] = {
            "score": round(1 - len(missing) / len(hazards), 3),
            "status": "pass" if not missing else "fail", "detail": {"unapproved_hazards": missing}}

    def verdict(self) -> dict[str, Any]:
        for step in (self.equipment, self.budget, self.timeline, self.power, self.controls, self.safety):
            step()
        statuses = {k: v["status"] for k, v in self.gates.items()}
        assessed = [s for s in statuses.values() if s != "not_assessed"]
        blockers = [k for k in ("equipment_range", "safety_compliance") if statuses.get(k) == "fail"]
        if not assessed:
            decision = "INSUFFICIENT_EVIDENCE"
        elif blockers:
            decision = "NO_GO"
        elif any(s in ("fail", "risk") for s in assessed) or len(assessed) < len(statuses):
            decision = "CONDITIONAL_GO"
        else:
            decision = "GO"
        risks = [{"gate": k, "severity": "blocker" if k in blockers else "major" if v["status"] == "fail" else "moderate",
                  "mitigation": "Resolve before launch" if k in blockers else "Re-plan resources or reduce scope"}
                 for k, v in self.gates.items() if v["status"] in ("fail", "risk")]
        downgrade = []
        if statuses.get("reagent_cost_budget") in ("fail", "risk"):
            downgrade.append("Reduce replicate arms or switch to a lower-cost reagent grade")
        if statuses.get("timeline_booking_capacity") in ("fail", "risk"):
            downgrade.append("Split into two phases and book the bottleneck instrument first")
        if statuses.get("statistical_power_replicates") in ("fail", "risk"):
            downgrade.append("Increase n per group or accept a larger minimal detectable effect")
        return {"go_no_go_decision": decision, "gate_scores": self.gates, "hard_blockers": blockers,
                "risk_matrix": risks, "downgrade_plan": downgrade,
                "uncertainties": [k for k, s in statuses.items() if s == "not_assessed"]}


def analyze(b: InputBundle) -> dict[str, Any]:
    plan = b.case.get("plan") or b.case.get("experiment") or b.case
    return FeasibilityGateEngine(plan if isinstance(plan, dict) else {}).verdict()


def scan(b: InputBundle) -> dict[str, Any]:
    return {
        "challenge_id": CHALLENGE_ID,
        "package": PACKAGE,
        "input_dir": str(b.dir),
        "case_json_found": bool(b.case),
        "text_files": sorted(b.texts),
        "csv_files": sorted(b.tables),
        "json_files": sorted(b.jsons),
    }


def verify(case_p: Path, res_p: Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": not errs, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description=PACKAGE + " pipeline")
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
        out = scan(InputBundle(Path(args.input_dir)))
    elif args.cmd == "run":
        bundle = InputBundle(Path(args.input_dir))
        out = analyze(bundle)
        out.setdefault("case_id", bundle.case.get("case_id", PACKAGE + "-case"))
        out.setdefault("status", "completed")
        out.setdefault("challenge_id", CHALLENGE_ID)
    else:
        out = verify(Path(args.case_json), Path(args.result_json))
    op = Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
