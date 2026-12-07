"""Apply reviewed EN duplicate replacements to source YAML only; never touches D1."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "practice/runtime-evidence/2026-12-06-semantic-duplicate-migrations.json"


def question_id(domain: str, stem: str) -> str:
    payload = f"en\0{domain}\0{stem.strip()}".encode("utf-8")
    return "s_" + hashlib.sha1(payload).hexdigest()[:16]


REPLACEMENTS = [
    {
        "domain": "grammar", "position": 27, "old_id": "s_f448af926527c421",
        "stem": "Bậc 2 · After the date caused confusion, Maya avoided ___ date-only wording in future invitations.",
        "options": ["to use", "using", "use", "to using"], "answer": 1,
        "explanation": "Avoid is followed by a gerund. The sentence says Maya stopped herself from using date-only wording; the other options do not fit the complement pattern.",
        "kept_partner_id": "s_79102c09149eae49", "reason": "Replace the duplicate would rather + subject + past-simple item with avoid + gerund.",
    },
    {
        "domain": "grammar", "position": 90, "old_id": "s_ebbaa442f9f81002",
        "stem": "Bậc 5 · By the time Maya noticed the error, the invitation ___ already been sent.",
        "options": ["has", "had", "was", "is"], "answer": 1,
        "explanation": "Had been sent is past perfect passive: the sending was complete before the past point when Maya noticed the error.",
        "kept_partner_id": "s_5e30311399d0f680", "reason": "Replace a second item asking whether present and past tenses can coexist with a past-perfect-passive sequence.",
    },
    {
        "domain": "grammar", "position": 19, "old_id": "s_a11055ca050a0d0f",
        "stem": "Bậc 3 · Noah made a second backup even though one was already safe. Chọn câu nói rõ hành động đã xảy ra nhưng không cần thiết.",
        "options": ["He needn't have made another backup.", "He didn't need to make another backup.", "He mustn't make another backup.", "He shouldn't make another backup."], "answer": 0,
        "explanation": "Needn't have + past participle says the person did the action, but it was unnecessary. Didn't need to says there was no need but does not explicitly confirm whether he acted; mustn't is a prohibition and shouldn't gives advice.",
        "kept_partner_id": "s_67f31ec5aa4dcafa", "reason": "In a three-item mixed-conditional cluster, keep #13 as the sole mixed-conditional item; replace this entry with a distinct modal-perfect meaning.",
    },
    {
        "domain": "grammar", "position": 77, "old_id": "s_d5190f306da16f16",
        "stem": "Bậc 3 · Viết lại “If I had saved the draft, I could have compared the versions” bằng cấu trúc đảo ngữ trang trọng.",
        "options": [
            "Had I saved the draft, I could have compared the versions.",
            "Had I save the draft, I could have compared the versions.",
            "Would I had saved the draft, I could have compared the versions.",
            "If had I saved the draft, I could have compared the versions.",
        ], "answer": 0,
        "explanation": "Formal conditional inversion omits if and places had before the subject: Had I saved. Keep the past result could have compared. The other choices use the wrong verb form, modal order, or retain if with inversion.",
        "kept_partner_id": "s_67f31ec5aa4dcafa", "reason": "Replace the second item in the mixed-conditional cluster with formal inversion of a third conditional.",
    },
    {
        "domain": "grammar", "position": 95, "old_id": "s_343035666762423a",
        "stem": "Bậc 5 · Mai đã ghi đè bản nháp hôm qua. Cô ấy nói: “I wish I ___ a copy first.” Chọn dạng đúng.",
        "options": ["made", "had made", "would make", "have made"], "answer": 1,
        "explanation": "Wish + past perfect expresses regret about an earlier event. The overwrite happened yesterday, so “I wish I had made a copy first” refers to a different past action that the speaker now regrets.",
        "kept_partner_id": "s_4870da09402a3482", "reason": "Replace a second dangling-participle item with a distinct past-regret target; retain the existing B4 participle item and its ID.",
    },
    {
        "domain": "grammar", "position": 20, "old_id": "s_dfba9b89cb78def9",
        "stem": "Bậc 3 · Khi còn làm ca sớm, anh ấy ___ dậy trước bình minh; giờ thì không.",
        "options": ["used to get", "is used to getting", "used getting", "use to get"], "answer": 0,
        "explanation": "Used to + base verb describes a discontinued past habit. Be used to + V-ing means being accustomed to something, so it does not fit the past-habit meaning here.",
        "kept_partner_id": "s_9f4b36c1c76121f4", "reason": "Replace a second be used to + gerund item with used to + base verb for a past habit.",
    },
    {
        "domain": "vocabulary", "position": 26, "old_id": "s_a1e23a1e8fba9f97",
        "stem": "Bậc 3 · Local clinics are struggling to ___ demand during the morning rush.",
        "options": ["meet", "attend", "reach", "complete"], "answer": 0,
        "explanation": "Meet demand means provide enough of what people need. Attend demand is not the standard collocation; reach and complete do not express meeting a need here.",
        "kept_partner_id": "s_dec00cc898985edd", "reason": "Replace a second put pressure/strain on public services collocation item with meet demand.",
    },
    {
        "domain": "vocabulary", "position": 9, "old_id": "s_6ab3315cb2e18c77",
        "stem": "After comparing three suppliers, the committee made a ___ decision.",
        "options": ["consider", "considerately", "consideration", "considered"], "answer": 3,
        "explanation": "Considered is an adjective meaning carefully thought about. Consider is a verb, considerately is an adverb, and consideration is a noun; none fits before decision.",
        "kept_partner_id": "s_a9ff295475d64fc6", "reason": "Replace the passive attribute X to Y item, which duplicates an active attribute X to Y item, with adjective word-form practice.",
    },
    {
        "domain": "vocabulary", "position": 49, "old_id": "s_1d47ee41f8931284",
        "stem": "The editor requested a ___ summary: one that reports the main findings in 100 words without repeating examples.",
        "options": ["concise", "speculative", "inconsistent", "temporary"], "answer": 0,
        "explanation": "The 100-word limit and instruction not to repeat examples describe a short, focused summary. Concise means brief while still giving the needed information.",
        "kept_partner_id": "s_147ce05bb432a14e", "reason": "Replace a second paraphrase-strength item about useful versus indispensable/inevitable with concise vocabulary in context.",
    },
    {
        "domain": "reading", "position": 82, "old_id": "s_26d56f4fe14f6b9b",
        "stem": "Bậc 5 · Người học thường không kịp làm Task 1 vì dành quá lâu cho Task 2. Kế hoạch nào trực tiếp xử lý vấn đề và vẫn hoàn thành đủ hai task?",
        "options": [
            "Extend Task 2 and leave Task 1 blank.",
            "Set a stop time for Task 2 and reserve the remaining time for Task 1.",
            "Record the attempt as complete if Task 2 reaches 250 words.",
            "Compare the Task 2 draft with a full-test score without noting duration.",
        ], "answer": 1,
        "explanation": "A fixed stop time protects the time needed for Task 1 and makes it possible to complete both tasks. The other choices leave a task unfinished or hide that the attempt was incomplete.",
        "kept_partner_id": "s_86674f8dc9b38d19", "reason": "Replace a second question about mislabelling an incomplete Writing attempt with a practical two-task time-allocation decision.",
    },
]


def serialize_question(question: dict) -> str:
    body = yaml.safe_dump(question, allow_unicode=True, sort_keys=False, width=110).rstrip("\n")
    lines = body.splitlines()
    return "- " + lines[0] + "\n" + "".join("  " + line + "\n" for line in lines[1:])


def apply_domain(domain: str, changes: list[dict]) -> list[dict]:
    path = ROOT / f"questions/{domain}.yaml"
    text = path.read_text(encoding="utf-8-sig")
    parsed = yaml.safe_load(text)
    questions = parsed["questions"]
    starts = [m.start() for m in re.finditer(r"(?m)^- type:", text)]
    if len(starts) != len(questions):
        raise RuntimeError(f"YAML block count mismatch for {domain}: {len(starts)} != {len(questions)}")
    blocks = [text[starts[i] : starts[i + 1] if i + 1 < len(starts) else len(text)] for i in range(len(starts))]
    records = []
    for change in changes:
        index = change["position"] - 1
        old = questions[index]
        old_id = question_id(domain, old["stem"])
        if old_id != change["old_id"]:
            raise RuntimeError(f"Refusing stale mapping at {domain}#{change['position']}: {old_id}")
        new = dict(old)
        for key in ("stem", "options", "answer", "explanation"):
            new[key] = change[key]
        new_id = question_id(domain, new["stem"])
        if new_id == old_id:
            raise RuntimeError(f"Replacement did not change ID at {domain}#{change['position']}")
        record = {
            "domain": domain,
            "file": f"questions/{domain}.yaml",
            "position": change["position"],
            "old_id": old_id,
            "new_id": new_id,
            "old_stem": old["stem"],
            "new_stem": new["stem"],
            "type_preserved": old["type"],
            "difficulty_preserved": old["difficulty"],
            "kept_partner_id": change["kept_partner_id"],
            "reason": change["reason"],
        }
        new["__migration_record"] = record
        records.append((index, new, record))
    for index, new, record in records:
        del new["__migration_record"]
        blocks[index] = serialize_question(new)
    replacement_ids = {record["new_id"] for _, _, record in records}
    untouched_ids = {
        question_id(domain, question["stem"])
        for index, question in enumerate(questions)
        if index not in {i for i, _, _ in records}
    }
    if replacement_ids & untouched_ids:
        raise RuntimeError(f"Replacement ID collision in {domain}")
    path.write_text(text[: starts[0]] + "".join(blocks), encoding="utf-8")
    verified = yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]
    for index, _, record in records:
        if question_id(domain, verified[index]["stem"]) != record["new_id"]:
            raise RuntimeError(f"Post-write ID verification failed: {record}")
    return [record for _, _, record in records]


def main() -> None:
    grouped: dict[str, list[dict]] = {}
    for change in REPLACEMENTS:
        grouped.setdefault(change["domain"], []).append(change)
    records = []
    for domain, changes in grouped.items():
        records.extend(apply_domain(domain, changes))
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps({
        "track": "en",
        "date": "2026-12-06",
        "authorization": "User authorized replacing one question in each confirmed duplicate pair, recording old-to-new IDs, and not seeding.",
        "method": "Source YAML only; preserve type and difficulty; verify each new stem-derived ID and ensure no replacement collides with an untouched ID.",
        "replacements": records,
        "seeded": False,
        "deployed": False,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"replacements": [{k: row[k] for k in ("domain", "position", "old_id", "new_id")} for row in records]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
