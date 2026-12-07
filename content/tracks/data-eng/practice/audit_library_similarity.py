"""Find semantic-overlap candidates across this track's library articles."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, json, math, re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "practice/runtime-evidence/library-similarity-2026-12-06.json"
STOP = set("""a an and are as at be by for from has have in into is it of on or that the their this to was were with from what when where which who why how use using used can may should must not than then also these those each every all any both more most other some such through across based about after before between into out source data table bài bậc này đó là và trong của với một các những được cho khi từ như theo để nếu thì có không hoặc trên vào bởi về giữa các thể được đã sẽ đang làm nào sao phần việc cách mức từng mọi nhiều rất phải cũng cần chúng họ ta mà""".split())

def read_doc(path):
    text = path.read_text(encoding="utf-8-sig")
    parts = text.split("---", 2)
    body = parts[2] if len(parts) == 3 else text
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", body)
    tokens = re.findall(r"[a-z0-9_]+|[à-ỹ]+", body.casefold())
    tokens = [t for t in tokens if len(t) > 2 and t not in STOP]
    features = Counter({"u:" + t: 1 for t in tokens})
    features.update("b:" + a + " " + b for a, b in zip(tokens, tokens[1:]))
    return body, features

paths = sorted((ROOT / "library").glob("*.md"))
docs = {p.stem: read_doc(p) for p in paths}
df = Counter()
for _, features in docs.values():
    df.update(features.keys())
vectors = {}
for slug, (_, features) in docs.items():
    vectors[slug] = {k: (1 + math.log(v)) * (1 + math.log((len(paths) + 1) / (df[k] + 1))) for k, v in features.items()}
norms = {slug: math.sqrt(sum(v * v for v in vec.values())) for slug, vec in vectors.items()}
pairs = []
slugs = sorted(vectors)
for i, left in enumerate(slugs):
    for right in slugs[i+1:]:
        a, b = vectors[left], vectors[right]
        if len(a) > len(b): a, b = b, a
        score = sum(v * b.get(k, 0) for k, v in a.items()) / (norms[left] * norms[right])
        pairs.append({"left": left, "right": right, "cosine": round(score, 4)})
pairs.sort(key=lambda row: row["cosine"], reverse=True)
paragraph_sources = defaultdict(set)
paragraph_text = {}
for slug, (body, _) in docs.items():
    for paragraph in re.split(r"\n\s*\n", body):
        norm = " ".join(re.sub(r"[`*_>#-]", " ", paragraph.casefold()).split())
        if len(norm) >= 160:
            paragraph_sources[norm].add(slug)
            paragraph_text[norm] = paragraph.strip()
shared_paragraphs = [
    {"articles": sorted(slugs), "normalized_chars": len(text), "text": paragraph_text[text]}
    for text, slugs in paragraph_sources.items() if len(slugs) > 1
]
shared_paragraphs.sort(key=lambda item: (-len(item["articles"]), -item["normalized_chars"]))
report = {
    "track": "data-eng",
    "article_count": len(paths),
    "method": "standard-library TF-IDF over normalized word unigrams and adjacent bigrams; code blocks/URLs/Markdown link destinations omitted",
    "candidate_threshold": 0.12,
    "candidate_count": sum(p["cosine"] >= 0.12 for p in pairs),
    "top_pairs": pairs[:40],
    "shared_exact_paragraphs_min_160_chars": shared_paragraphs,
    "source_sha256": {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
    "manual_review": {
        "status": "completed" if (ROOT / "library-similarity-review.md").is_file() else "pending",
        "decisions_file": "library-similarity-review.md",
        "reviewed_candidate_pairs": sum(p["cosine"] >= 0.12 for p in pairs) if (ROOT / "library-similarity-review.md").is_file() else 0,
    },
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"articles": len(paths), "pairs": report["candidate_count"], "top_pairs": pairs[:25]}, ensure_ascii=False, indent=2))
