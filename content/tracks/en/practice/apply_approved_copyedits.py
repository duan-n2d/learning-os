"""Apply the user-approved EN copyedit migrations to source YAML only; never seeds."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "practice/runtime-evidence/2026-12-06-approved-copyedit-migrations.json"
BACKUP = ROOT / "practice/runtime-evidence/2026-12-06-approved-copyedits-before"
APPROVAL = "User approved applying all 26 EN copyedit old-to-new changes on 2026-12-06; source-only, no seed/deploy."


def question_id(domain: str, stem: str) -> str:
    payload = f"en\0{domain}\0{stem.strip()}".encode("utf-8")
    return "s_" + hashlib.sha1(payload).hexdigest()[:16]


def serialize_question(question: dict) -> str:
    body = yaml.safe_dump(question, allow_unicode=True, sort_keys=False, width=110).rstrip("\n")
    lines = body.splitlines()
    return "- " + lines[0] + "\n" + "".join("  " + line + "\n" for line in lines[1:])


def main() -> None:
    proposals = json.loads((ROOT / "question-copyedit-proposals-2026-12-06.json").read_text(encoding="utf-8"))["proposals"]
    assert len(proposals) == 26
    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in proposals:
        grouped[item["domain"]].append(item)

    all_current = []
    parsed_by_domain = {}
    source_by_domain = {}
    for path in (ROOT / "questions").glob("*.yaml"):
        source = path.read_text(encoding="utf-8-sig")
        doc = yaml.safe_load(source)
        parsed_by_domain[doc["domain"]] = doc
        source_by_domain[doc["domain"]] = (path, source)
        all_current.extend(question_id(doc["domain"], q["stem"]) for q in doc["questions"])
    assert len(set(all_current)) == len(all_current), "Current IDs are not unique before migration"

    updates = {}
    migrations = []
    proposed_ids = []
    for domain, items in grouped.items():
        path, source = source_by_domain[domain]
        doc = parsed_by_domain[domain]
        questions = doc["questions"]
        starts = [i for i, line in enumerate(source.splitlines(keepends=True)) if line.startswith("- type:")]
        lines = source.splitlines(keepends=True)
        assert len(starts) == len(questions), (domain, len(starts), len(questions))
        offsets = []
        cursor = 0
        for line in lines:
            offsets.append(cursor)
            cursor += len(line)
        blocks = [source[offsets[starts[i]]:offsets[starts[i + 1]] if i + 1 < len(starts) else len(source)] for i in range(len(starts))]
        seen_positions = set()
        for item in items:
            index = item["position"] - 1
            assert index not in seen_positions
            seen_positions.add(index)
            old = questions[index]
            assert question_id(domain, old["stem"]) == item["old_id"], (domain, item["position"], item["old_id"])
            assert question_id(domain, item["new_stem"]) == item["new_id"]
            assert old["type"] == item["type_preserved"] and old["difficulty"] == item["difficulty_preserved"]
            new = dict(old)
            new["stem"] = item["new_stem"]
            new_id = question_id(domain, new["stem"])
            assert new_id != item["old_id"]
            proposed_ids.append(new_id)
            blocks[index] = serialize_question(new)
            migrations.append({
                "domain": domain,
                "file": f"questions/{domain}.yaml",
                "position": item["position"],
                "old_id": item["old_id"],
                "new_id": new_id,
                "old_stem": old["stem"],
                "new_stem": item["new_stem"],
                "type_preserved": old["type"],
                "difficulty_preserved": old["difficulty"],
                "reason": item["reason"],
                "approval_date": "2026-12-06",
                "approval": APPROVAL,
            })
        header = source[:offsets[starts[0]]]
        updates[path] = header + "".join(blocks)

    assert len(set(proposed_ids)) == 26
    assert not set(proposed_ids) & set(all_current), "A proposed ID collides with a current question"
    BACKUP.mkdir(exist_ok=False)
    manifest_path = ROOT / "practice/runtime-evidence/approved-question-migrations.json"
    (BACKUP / "approved-question-migrations.before.json").write_bytes(manifest_path.read_bytes())
    for path, _ in source_by_domain.values():
        if path.stem in grouped:
            (BACKUP / path.name).write_bytes(path.read_bytes())

    for path, new_source in updates.items():
        path.write_text(new_source, encoding="utf-8")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    existing_old = {row["old_id"] for row in manifest["migrations"]}
    assert not existing_old & {row["old_id"] for row in migrations}
    manifest["approval"] += " " + APPROVAL
    manifest["migrations"].extend(migrations)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for domain, items in grouped.items():
        actual = yaml.safe_load(source_by_domain[domain][0].read_text(encoding="utf-8"))["questions"]
        for item in items:
            q = actual[item["position"] - 1]
            assert q["stem"] == item["new_stem"]
            assert question_id(domain, q["stem"]) == item["new_id"]

    EVIDENCE.write_text(json.dumps({
        "passed": True,
        "track": "en",
        "date": "2026-12-06",
        "authorization": APPROVAL,
        "count": len(migrations),
        "migrations": migrations,
        "source_files_changed": sorted(path.relative_to(ROOT).as_posix() for path in updates),
        "seeded": False,
        "deployed": False,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": True, "migrations": len(migrations), "ids": [{k: m[k] for k in ("domain", "position", "old_id", "new_id")} for m in migrations], "seeded": False, "deployed": False}, ensure_ascii=False))


if __name__ == "__main__":
    main()
