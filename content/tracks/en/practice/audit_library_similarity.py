"""Find EN library article-similarity candidates for manual scope review."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import math
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "practice/runtime-evidence/2026-12-06-followup-current/library-similarity.json"
MANUAL_REVIEW = ROOT / "library-similarity-review.md"
STOP = set("""a an and are as at be been being by can could did do does for from had has have he her hers him his i if in into is it its me my of on or our she should that the their them they this those through to was we were what when where which who will with would you your after before during about also each every both more most other some such than then these those however therefore learner learners question questions answer answers choose complete select sentence passage example examples practice task tasks stage level band learn learning article""".split())


def read_doc(path):
    text = path.read_text(encoding="utf-8-sig")
    parts = text.split("---", 2)
    body = parts[2] if len(parts) == 3 else text
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", body)
    tokens = re.findall(r"[a-z0-9_]+|[à-ỹ]+", body.casefold())
    tokens = [token for token in tokens if len(token) > 2 and token not in STOP]
    features = Counter({"u:" + token: 1 for token in tokens})
    features.update("b:" + left + " " + right for left, right in zip(tokens, tokens[1:]))
    return body, features


paths = sorted((ROOT / "library").glob("*.md"))
docs = {path.stem: read_doc(path) for path in paths}
df = Counter()
for _, features in docs.values():
    df.update(features.keys())
vectors = {
    slug: {key: (1 + math.log(value)) * (1 + math.log((len(paths) + 1) / (df[key] + 1)))
           for key, value in features.items()}
    for slug, (_, features) in docs.items()
}
norms = {slug: math.sqrt(sum(value * value for value in vector.values())) for slug, vector in vectors.items()}
pairs = []
slugs = sorted(vectors)
for index, left in enumerate(slugs):
    for right in slugs[index + 1:]:
        a, b = vectors[left], vectors[right]
        if len(a) > len(b):
            a, b = b, a
        score = sum(value * b.get(key, 0) for key, value in a.items()) / (norms[left] * norms[right])
        pairs.append({"left": left, "right": right, "cosine": round(score, 4)})
pairs.sort(key=lambda row: row["cosine"], reverse=True)
paragraph_sources = defaultdict(set)
paragraph_text = {}
for slug, (body, _) in docs.items():
    for paragraph in re.split(r"\n\s*\n", body):
        normalized = " ".join(re.sub(r"[`*_>#-]", " ", paragraph.casefold()).split())
        if len(normalized) >= 160:
            paragraph_sources[normalized].add(slug)
            paragraph_text[normalized] = paragraph.strip()
shared = [
    {"articles": sorted(paragraph_sources[text]), "normalized_chars": len(text), "text": paragraph_text[text]}
    for text in paragraph_sources if len(paragraph_sources[text]) > 1
]
shared.sort(key=lambda row: (-len(row["articles"]), -row["normalized_chars"]))
threshold = 0.12
OUT.parent.mkdir(parents=True, exist_ok=True)
report = {
    "track": "en",
    "article_count": len(paths),
    "method": "standard-library TF-IDF over word unigrams and adjacent bigrams; code blocks, URLs, and Markdown link destinations omitted",
    "candidate_threshold": threshold,
    "candidate_count": sum(pair["cosine"] >= threshold for pair in pairs),
    "top_pairs": pairs[:40],
    "shared_exact_paragraphs_min_160_chars": shared,
    "source_sha256": {path.stem: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
    "manual_review": {
        "status": "complete" if MANUAL_REVIEW.exists() else "pending",
        "report": "library-similarity-review.md" if MANUAL_REVIEW.exists() else None,
        "report_sha256": hashlib.sha256(MANUAL_REVIEW.read_bytes()).hexdigest() if MANUAL_REVIEW.exists() else None,
    },
}
OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"articles": len(paths), "candidate_count": report["candidate_count"],
                  "top_pairs": pairs[:25], "shared_exact_paragraphs": len(shared)}, ensure_ascii=False, indent=2))
