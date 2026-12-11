"""Compare the 23 approved legacy card identities with the reviewed source.

Reads Git/source files only. It never reads D1, seeds, or deploys.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

import yaml

TRACK_DIR = Path(__file__).resolve().parents[1]
REPO = TRACK_DIR.parents[2]
BASE = "b4de008341de3651021f26a65cfc8fd8ad2709c4"
EVIDENCE = TRACK_DIR / "practice/runtime-evidence/legacy-card-id-comparison.json"


def card_id(deck: str, front: str) -> str:
    digest = hashlib.sha1((deck + "\0" + front.strip()).encode("utf-8")).hexdigest()[:16]
    return "s_" + digest


def old_deck(deck: str) -> dict:
    raw = subprocess.check_output(
        ["git", "show", f"{BASE}:content/tracks/ai-eng/decks/{deck}.yaml"],
        cwd=REPO,
    )
    return yaml.safe_load(raw.decode("utf-8"))


registry = json.loads((REPO / "content/identities/cards.json").read_text("utf-8"))
overrides = {(row["deck_id"], row["front"]): row["id"] for row in registry["overrides"]}
retirements = {row["id"]: row["canonical_id"] for row in registry["retirements"]}
base_decks = {name: old_deck(name) for name in ("ai-agents-mcp-graph", "ai-llm-rag", "ai-career-llmops")}
legacy = {}
for deck, document in base_decks.items():
    for card in document["cards"]:
        identity = card_id(deck, card["front"])
        assert identity not in legacy, f"duplicate legacy identity: {identity}"
        legacy[identity] = {"deck_id": deck, "front": card["front"]}

active = {}
normalized_fronts = {}
for path in (TRACK_DIR / "decks").glob("*.yaml"):
    document = yaml.safe_load(path.read_text("utf-8"))
    for card in document["cards"]:
        key = (document["id"], card["front"].strip())
        identity = overrides.get(key, card_id(*key))
        assert identity not in active, f"duplicate active identity: {identity}"
        active[identity] = {"deck_id": key[0], "front": key[1]}
        front_key = " ".join(card["front"].casefold().split())
        assert front_key not in normalized_fronts, f"duplicate normalized front: {card['front']}"
        normalized_fronts[front_key] = path.name

rows = []
for line in (TRACK_DIR / "card-migration-map.md").read_text("utf-8").splitlines():
    if not line.startswith("|s_"):
        continue
    old_id, old_deck_id, target_hash_id, target_deck_id, front = [part.strip() for part in line.strip("|").split("|")]
    assert old_id in legacy and legacy[old_id] == {"deck_id": old_deck_id, "front": front}
    if target_deck_id == "ai-graph-optional":
        assert active.get(old_id) == {"deck_id": target_deck_id, "front": front}, f"moved card ID changed: {front}"
        assert overrides[(target_deck_id, front)] == old_id
        assert target_hash_id not in active, f"unneeded location-hash ID remains active: {front}"
        status, active_id = "moved; original ID retained", old_id
    else:
        assert retirements.get(old_id) == target_hash_id, f"retirement/canonical mismatch: {front}"
        assert target_hash_id in active, f"canonical card missing: {front}"
        assert old_id not in active, f"redundant original still active: {front}"
        status, active_id = "archived; history retained; canonical remains active", target_hash_id
    rows.append({"front": front, "old_id": old_id, "old_deck_id": old_deck_id,
                 "target_hash_id": target_hash_id, "target_deck_id": target_deck_id,
                 "result": status, "active_id": active_id})

assert len(rows) == 23
assert Counter(row["result"] for row in rows) == {
    "moved; original ID retained": 14,
    "archived; history retained; canonical remains active": 9,
}
retired_ids = set(retirements)
assert len(legacy) == 167
assert len(legacy.keys() & active.keys()) == 158
assert len(retired_ids) == 9 and retired_ids <= legacy.keys() and not retired_ids & active.keys()
assert legacy.keys() <= active.keys() | retired_ids
assert len(active) == 324
assert len(active.keys() - legacy.keys()) == 166

report = {
    "baseline_commit": BASE,
    "current_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
    "scope": "Source identity comparison only; no D1 read/write, seed, or deployment.",
    "rows": rows,
    "summary": {
        "legacy_id_count": len(legacy),
        "legacy_ids_preserved_active": len(legacy.keys() & active.keys()),
        "legacy_ids_retained_archived": len(retired_ids),
        "legacy_ids_missing_or_unmapped": len(legacy.keys() - active.keys() - retired_ids),
        "moved_cards_kept_original_id": 14,
        "duplicate_cards_archived_without_history_merge": 9,
        "unneeded_location_hash_ids_active": 0,
        "active_current_cards": len(active),
        "new_curriculum_ids": len(active.keys() - legacy.keys()),
        "normalized_duplicate_active_fronts": 0,
    },
    "approved": True,
    "seeded": False,
    "deployed": False,
}
EVIDENCE.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
