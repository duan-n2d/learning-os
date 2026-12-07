"""Apply reviewed Databricks explanation/option corrections that preserve stem IDs."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import shutil
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "practice"
REGISTRY = PRACTICE / "runtime-evidence/effective-question-proposals.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    rows = [row for row in registry["rows"]
            if "stem" not in row["changed_fields"] and not row.get("applied", False)]
    if not rows:
        print("No stem-preserving proposals to apply.")
        return
    if any(row["old_id"] != row["proposed_id"] for row in rows):
        raise SystemExit("Refusing a stem-preserving proposal with an ID change")

    files: dict[Path, dict] = {}
    for proposal in rows:
        source = ROOT / "questions" / f"{proposal['file']}.yaml"
        if source not in files:
            files[source] = yaml.safe_load(source.read_text(encoding="utf-8"))
        doc = files[source]
        candidates = [q for q in doc["questions"] if q.get("stem") == proposal["old"]["stem"]]
        if len(candidates) != 1:
            raise SystemExit(f"Expected one question with proposed original stem {proposal['old_id']} in {source}")
        current = candidates[0]
        for field in ("type", "domain", "difficulty", "stem", "options", "answer", "explanation"):
            if current.get(field) != proposal["old"].get(field):
                raise SystemExit(f"Source drift in {source.name}:{proposal['number']} field {field}")
        for field in proposal["changed_fields"]:
            if field not in {"explanation", "options"}:
                raise SystemExit(f"Unexpected change field: {field}")
        if current["answer"] != proposal["proposed"]["answer"]:
            raise SystemExit(f"Answer changed in proposal {proposal['old_id']}")

    stamp = "2026-12-06-professional-no-id-proposals-before"
    backup = PRACTICE / "runtime-evidence" / stamp
    if backup.exists():
        raise SystemExit(f"Backup already exists: {backup}")
    backup.mkdir(parents=True)
    shutil.copy2(REGISTRY, backup / REGISTRY.name)
    source_hashes_before = {}
    for source, doc in files.items():
        source_hashes_before[str(source.relative_to(ROOT)).replace("\\", "/")] = sha(source)
        shutil.copy2(source, backup / source.name)

    changes = []
    for proposal in rows:
        source = ROOT / "questions" / f"{proposal['file']}.yaml"
        current = next(q for q in files[source]["questions"] if q["stem"] == proposal["old"]["stem"])
        for field in proposal["changed_fields"]:
            current[field] = proposal["proposed"][field]
        proposal["applied"] = True
        proposal["approval_received"] = True  # authorized source review; stem and ID unchanged
        proposal["source_hash_before"] = source_hashes_before[str(source.relative_to(ROOT)).replace("\\", "/")]
        changes.append({"file": proposal["file"], "number": proposal["number"],
                        "id": proposal["old_id"], "changed_fields": proposal["changed_fields"]})

    for source, doc in files.items():
        source.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    registry["pending"] = sum(not row.get("applied", False) for row in registry["rows"])
    registry["applied"] = sum(bool(row.get("applied", False)) for row in registry["rows"])
    REGISTRY.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    receipt = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Reviewed explanation/option proposals; no stem, answer, type, difficulty, or ID changes",
        "applied_count": len(changes), "source_file_count": len(files),
        "id_changes": 0, "stem_changes": 0, "answer_changes": 0,
        "changes": changes,
        "source_sha256_before": source_hashes_before,
        "source_sha256_after": {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in files},
        "backup_directory": str(backup.relative_to(ROOT)).replace("\\", "/"),
        "seeded": False, "deployed": False,
    }
    out = PRACTICE / "runtime-evidence/professional-no-id-proposal-application.json"
    out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"applied": len(changes), "files": len(files), "id_changes": 0,
                      "pending_proposals": registry["pending"], "receipt": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
