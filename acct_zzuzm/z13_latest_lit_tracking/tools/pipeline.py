#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z13_latest_lit_tracking (challenge-1e85736f)."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


class IncrementalTrackerPipeline:
    """Tracks incremental literature snapshots, version promotions, retractions, and UTC window backfills."""

    def __init__(self, input_dir: Path | None = None) -> None:
        self.input_dir = input_dir

    @staticmethod
    def _norm_doi(doi: Any) -> str:
        s = str(doi or "").strip().lower()
        return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s)

    @staticmethod
    def _norm_arxiv(ax: Any) -> str:
        s = str(ax or "").strip().lower()
        return re.sub(r"v\d+$", "", s)

    @staticmethod
    def _norm_title(title: Any) -> str:
        return re.sub(r"\W+", "", str(title or "").lower())

    def _rec_key(self, rec: dict[str, Any]) -> str:
        doi = self._norm_doi(rec.get("doi"))
        if doi:
            return f"doi:{doi}"
        ax = self._norm_arxiv(rec.get("arxiv_id") or rec.get("arxiv"))
        if ax:
            return f"arxiv:{ax}"
        rid = str(rec.get("id") or "").strip()
        if rid:
            return f"id:{rid}"
        return f"title:{self._norm_title(rec.get('title'))}"

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.relative_to(self.input_dir).as_posix() for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"challenge_id": "challenge-1e85736f", "input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def track_updates(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        if not cp.is_file():
            cp = self.input_dir / "input.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}

        prev_list = case_obj.get("previous_snapshot") or case_obj.get("prior_state") or []
        curr_list = case_obj.get("current_snapshot") or case_obj.get("new_batch") or []
        if not prev_list and (self.input_dir / "previous_snapshot.json").is_file():
            prev_list = json.loads((self.input_dir / "previous_snapshot.json").read_text(encoding="utf-8"))
        if not curr_list and (self.input_dir / "current_snapshot.json").is_file():
            curr_list = json.loads((self.input_dir / "current_snapshot.json").read_text(encoding="utf-8"))

        prior_map: dict[str, dict[str, Any]] = {}
        for r in prev_list:
            if isinstance(r, dict):
                prior_map[self._rec_key(r)] = r

        window = case_obj.get("window") or {}
        w_start = str(window.get("start") or "")
        w_end = str(window.get("end") or "")

        new_items, updated_items, suppressed_dups, retractions, backfills = [], [], [], [], []
        seen_curr: set[str] = set()

        for rec in curr_list:
            if not isinstance(rec, dict):
                continue
            key = self._rec_key(rec)
            if key in seen_curr:
                suppressed_dups.append({"key": key, "record": rec, "reason": "duplicate_in_current_snapshot"})
                continue
            seen_curr.add(key)

            status_txt = str(rec.get("status") or rec.get("notice") or "").lower()
            if any(k in status_txt for k in ("retract", "erratum", "correction", "withdrawn")):
                retractions.append({"key": key, "status": status_txt, "record": rec})

            pub_d = str(rec.get("published_date") or "")
            idx_d = str(rec.get("indexed_date") or "")
            if w_start and pub_d and idx_d and pub_d < w_start <= idx_d:
                backfills.append({"key": key, "published_date": pub_d, "indexed_date": idx_d})

            if key not in prior_map:
                new_items.append(rec)
            elif prior_map[key] != rec:
                prev_stage = str(prior_map[key].get("stage") or prior_map[key].get("version_type") or "preprint")
                curr_stage = str(rec.get("stage") or rec.get("version_type") or "")
                updated_items.append({
                    "key": key,
                    "transition": f"{prev_stage} -> {curr_stage}" if curr_stage else "metadata_updated",
                    "record": rec,
                })
            else:
                suppressed_dups.append({"key": key, "record": rec, "reason": "already_seen_unchanged"})

        replay_payload = json.dumps(
            {"new": [self._rec_key(x) for x in new_items], "upd": [x["key"] for x in updated_items], "ret": [x["key"] for x in retractions]},
            sort_keys=True,
        )
        replay_hash = hashlib.sha256(replay_payload.encode("utf-8")).hexdigest()

        return {
            "case_id": case_obj.get("case_id", "z13-case"),
            "status": "completed",
            "new_items": new_items,
            "updated_items": updated_items,
            "suppressed_duplicates": suppressed_dups,
            "retractions_or_corrections": retractions,
            "window_audit": {
                "window_start": w_start,
                "window_end": w_end,
                "delayed_indexing_backfills": backfills,
                "idempotent_replay_hash": replay_hash,
            },
            "counts": {
                "new": len(new_items),
                "updated": len(updated_items),
                "suppressed_duplicates": len(suppressed_dups),
                "retractions": len(retractions),
                "backfills": len(backfills),
            },
        }

    @staticmethod
    def verify(case_p: Path, res_p: Path) -> dict[str, Any]:
        case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
        if not res_obj.get("case_id"):
            errs.append("Missing case_id")
        if not res_obj.get("status"):
            errs.append("Missing status")
        return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z13 latest literature tracking pipeline")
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
        out = IncrementalTrackerPipeline(Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = IncrementalTrackerPipeline(Path(args.input_dir)).track_updates()
    else:
        out = IncrementalTrackerPipeline.verify(Path(args.case_json), Path(args.result_json))
    op = Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
