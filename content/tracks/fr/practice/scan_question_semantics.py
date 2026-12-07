from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "practice" / "runtime-evidence" / "question-semantic-candidates.json"
STOP = set(
    "a au aux avec ce ces cette dans de des du elle elles en est et il ils je la le les leur lui ma mais me mes mon ne ni nous on ou par pas pour que qui sa se ses son sur ta te tes ton tu un une vous votre vos".split()
)


def prompt_text(domain: str, stem: str) -> str:
    if domain == "comprehension":
        # Reading items often repeat the same passage; compare the question task,
        # not the shared source passage.
        lines = [line.strip() for line in stem.splitlines() if line.strip()]
        return lines[-1] if lines else stem
    if domain == "vocabulary":
        quoted = re.findall(r"[«“\"]([^»”\"]+)[»”\"]", stem)
        if quoted:
            return quoted[-1]
    return stem


def terms(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).casefold()
    return [t for t in re.findall(r"[\wÀ-ÿ]+(?:['’-][\wÀ-ÿ]+)?", text) if t not in STOP and len(t) > 1]


def vector(text: str) -> Counter[str]:
    words = terms(text)
    counts: Counter[str] = Counter(words)
    counts.update(f"{a} {b}" for a, b in zip(words, words[1:]))
    return counts


def cosine(left: Counter[str], right: Counter[str]) -> float:
    dot = sum(value * right.get(token, 0) for token, value in left.items())
    norm_left = math.sqrt(sum(value * value for value in left.values()))
    norm_right = math.sqrt(sum(value * value for value in right.values()))
    return dot / (norm_left * norm_right) if norm_left and norm_right else 0.0


def question_id(domain: str, stem: str) -> str:
    value = "\0".join(("fr", domain, stem.strip())).encode("utf-8")
    return "s_" + hashlib.sha1(value).hexdigest()[:16]


def main() -> None:
    results = []
    counts = {}
    all_items = []
    for path in sorted((ROOT / "questions").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        domain = str(data.get("domain", path.stem))
        questions = data["questions"]
        counts[domain] = len(questions)
        vectors = [vector(prompt_text(domain, q["stem"])) for q in questions]
        for i, j in itertools.combinations(range(len(questions)), 2):
            score = cosine(vectors[i], vectors[j])
            if score < 0.4:
                continue
            a, b = questions[i], questions[j]
            results.append({
                "left": {"domain": domain, "number": i + 1, "id": question_id(domain, a["stem"]), "stem": a["stem"], "type": a["type"], "difficulty": a.get("difficulty")},
                "right": {"domain": domain, "number": j + 1, "id": question_id(domain, b["stem"]), "stem": b["stem"], "type": b["type"], "difficulty": b.get("difficulty")},
                "lexical_similarity": round(score, 4),
                "review_status": "manual_review_required",
            })
        all_items.extend((domain, i, q, v) for i, (q, v) in enumerate(zip(questions, vectors), 1))
    cross_results = []
    for left, right in itertools.combinations(all_items, 2):
        left_domain, left_number, a, av = left
        right_domain, right_number, b, bv = right
        if left_domain == right_domain:
            continue
        score = cosine(av, bv)
        if score < 0.35:
            continue
        cross_results.append({
            "left": {"domain": left_domain, "number": left_number, "id": question_id(left_domain, a["stem"]), "stem": a["stem"], "type": a["type"], "difficulty": a.get("difficulty")},
            "right": {"domain": right_domain, "number": right_number, "id": question_id(right_domain, b["stem"]), "stem": b["stem"], "type": b["type"], "difficulty": b.get("difficulty")},
            "lexical_similarity": round(score, 4),
            "review_status": "manual_review_required",
        })
    cross_results.sort(key=lambda row: row["lexical_similarity"], reverse=True)
    results.sort(key=lambda row: row["lexical_similarity"], reverse=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "track": "fr",
        "method": "NFKC/casefold token and adjacent-token cosine; comprehension compares final prompt line; vocabulary compares quoted target; within-domain threshold 0.40; cross-domain threshold 0.35",
        "scope": counts,
        "candidate_thresholds": {"within_domain": 0.4, "cross_domain": 0.35},
        "limitations": [
            "Lexical similarity is a candidate generator, not a semantic duplicate verdict.",
            "Different wording can express the same task; low similarity does not prove uniqueness.",
            "Shared passages are excluded from comprehension vectors; answers and explanations require manual review.",
        ],
        "candidates": results,
        "cross_domain_candidates": cross_results,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"scope": counts, "within_domain_candidates": len(results), "cross_domain_candidates": len(cross_results), "output": str(OUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
