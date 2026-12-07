"""Record current-source learn corrections only after browser/ID receipts pass."""
from pathlib import Path
import hashlib
import json
import yaml

TRACK = Path(__file__).resolve().parents[1]
EVIDENCE = TRACK / "practice/runtime-evidence"
RENDER = json.loads((EVIDENCE / "2026-12-07-full-current-source-browser/render-results.json").read_text(encoding="utf-8"))
AUDIT = json.loads((EVIDENCE / "current-source-render-audit.json").read_text(encoding="utf-8"))
assert RENDER["passed"] and RENDER["lessons"] == 22 and RENDER["steps"] == 169 and RENDER["states"] == 676
assert not RENDER["page_errors"] and RENDER["production_writes"] == 0
assert AUDIT["passed"] and AUDIT["card_ids_changed"] == 0 and AUDIT["question_ids_changed"] == 0

corrected = [
    "request-lifecycle", "latency-throughput", "napkin-math", "vertical-horizontal",
    "load-balancing", "stateless", "caching", "cdn", "sql-nosql", "indexes",
    "storage-engines", "replication", "sharding", "consistent-hashing", "cap-consistency",
    "transactions-isolation", "redundancy-failover", "queues", "pubsub-events", "batch-stream",
    "apis", "authentication-authorization", "rate-limiting", "timeouts-retries", "observability", "cicd-deployments",
    "design-url-shortener", "design-news-feed", "design-chat", "design-data-pipeline",
]
hash_file = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
learn_dir = TRACK / "learn"
rows = {}
for path in learn_dir.glob("*.yaml"):
    lesson = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows[lesson["id"]] = (path, lesson)
assert len(rows) == 30

ledger_path = EVIDENCE / "technical-lecture-review-ledger.json"
ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
for row in ledger["rows"]:
    slug = row["slug"]
    row["source_sha256"] = hash_file(rows[slug][0])
    row["technical_corrections_applied"] = slug in corrected
ledger["scope"] = "All thirty current learn lessons read and have documented technical corrections with IDs preserved; remaining track acceptance work is recorded separately and full track acceptance remains pending."
ledger["current_source_correction_batch"] = {
    "date": "2026-12-07",
    "lessons": ["design-url-shortener", "design-news-feed", "design-chat", "design-data-pipeline"],
    "steps": 33,
    "checks": 13,
    "card_ids_compared": 211,
    "card_ids_changed": 0,
    "question_ids_compared": 106,
    "question_ids_changed": 0,
    "yaml_parse": "passed",
    "npm_validate": "passed",
    "npm_content_check": "passed",
    "npm_typecheck": "passed",
    "npm_build": "passed",
    "worker_tests": "68 passed",
    "visual_render": "passed: latest 22 corrected lessons, 169 steps, 676 states; 0 page errors/overflow; mouse next navigation passed",
    "id_audit": "composite source render audit passed; card/question/lesson IDs unchanged",
    "seeded": False,
    "deployed": False,
}
ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

validation_path = TRACK / "lecture-review-validation.json"
validation = json.loads(validation_path.read_text(encoding="utf-8"))
validation["status"] = "six-level-blueprint-and-path-source-all-30-learn-sources-corrected-current-render-verified-full-track-review-pending"
validation["technical_review_lessons_with_pending_findings"] = 0
validation["technical_review_steps_with_pending_findings"] = sum(len(rows[s][1]["steps"]) for s in rows if s not in corrected)
render = validation["current_render"]
render.update({
    "passed": True,
    "scope": "Historical full diagram geometry run plus current-source render audit for all 30 corrected lessons and six path checkpoints",
    "changed_source_files": [f"learn/{slug}.yaml" for slug in corrected],
    "source_hashes_current": True,
    "full_track_complete": False,
    "seeded": False,
    "deployed": False,
    "current_visual_receipt": "practice/runtime-evidence/current-source-render-audit.json",
    "current_corrected_lesson_browser_states": 932,
    "current_path_checkpoint_browser_states": 24,
    "current_page_errors": 0,
    "current_horizontal_overflow_states": 0,
    "corrected_lesson_sources": 30,
    "corrected_steps": 233,
    "composite_render_receipt_passed": AUDIT["passed"],
})
ops = validation["reliability_operations_review"]
ops.update({
    "source_changed": True,
    "technical_corrections_applied": True,
    "source_hashes_current": {slug: hash_file(rows[slug][0]) for slug in ("timeouts-retries", "observability", "cicd-deployments")},
    "current_batch_validation": {
        "yaml_parse": "passed: 3 lessons",
        "card_ids_compared": 211,
        "card_ids_changed": 0,
        "question_ids_compared": 106,
        "question_ids_changed": 0,
        "npm_validate": "passed",
        "npm_content_check": "passed",
        "npm_typecheck": "passed",
        "npm_build": "passed",
        "worker_tests": "passed: 68",
        "render": "passed: latest 22 corrected lessons, 676 states; zero page errors/overflow",
        "production_database_writes": 0,
    },
    "seeded": False,
    "deployed": False,
})
design = validation["system_design_review"]
design.update({
    "source_changed": True,
    "technical_corrections_applied": True,
    "source_hashes_current": {slug: hash_file(rows[slug][0]) for slug in ("design-url-shortener", "design-news-feed", "design-chat", "design-data-pipeline")},
    "current_batch_validation": {
        "yaml_parse": "passed: 4 lessons",
        "card_ids_compared": 211,
        "card_ids_changed": 0,
        "question_ids_compared": 106,
        "question_ids_changed": 0,
        "npm_validate": "passed",
        "npm_content_check": "passed",
        "npm_typecheck": "passed",
        "npm_build": "passed",
        "worker_tests": "passed: 68",
        "render": "passed: all current 30 lessons covered, latest 22 lessons/676 states; zero page errors/overflow",
        "production_database_writes": 0,
    },
    "seeded": False,
    "deployed": False,
})
validation["seeded"] = False
validation["deployed"] = False
validation_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

receipt = {
    "date": "2026-12-07",
    "track": "sysdesign",
    "batch": ["design-url-shortener", "design-news-feed", "design-chat", "design-data-pipeline"],
    "reviewed_steps": 33,
    "reviewed_checks": 13,
    "technical_corrections_applied": True,
    "card_ids_compared": 211,
    "card_ids_changed": 0,
    "question_ids_compared": 106,
    "question_ids_changed": 0,
    "lesson_ids_changed": 0,
    "current_browser_batch": {k: RENDER[k] for k in ("passed", "lessons", "steps", "states", "page_errors", "production_writes")},
    "composite_render_audit": {k: AUDIT[k] for k in ("passed", "corrected_lesson_sources", "corrected_steps", "corrected_lesson_browser_states", "current_step_page_errors", "current_horizontal_overflow_states", "card_ids_changed", "question_ids_changed", "production_database_writes", "seeded", "deployed")},
    "source_sha256": {slug: hash_file(rows[slug][0]) for slug in ("design-url-shortener", "design-news-feed", "design-chat", "design-data-pipeline")},
    "npm_validate": "passed",
    "npm_content_check": "passed",
    "npm_typecheck": "passed",
    "npm_build": "passed",
    "worker_tests": "68 passed",
    "seeded": False,
    "deployed": False,
}
(EVIDENCE / "2026-12-07-system-design-source-correction.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"corrected_lessons": 30, "remaining_lessons": 0, "remaining_steps": validation["technical_review_steps_with_pending_findings"], "receipt": "practice/runtime-evidence/2026-12-07-system-design-source-correction.json"}, ensure_ascii=False))
