"""Rank FR library article pairs for manual scope review; no automatic merge decisions."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import math
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "practice/runtime-evidence/2026-12-06-followup/library-similarity.json"
MANUAL_REVIEW = ROOT / "library-similarity-review.md"
STOP = set("""a afin ainsi alors au aucun aucune aussi aux avec avoir ce ceci cela celle celles celui ceux chaque chez ci comme comment dans de des du donc dont elle elles en encore est et être eux fait faire fois font hors ici il ils je la le les leur leurs lui ma mais même mes moi mon ne nos notre nous on ou où par parce pas peu peut plus pour pourquoi quand que quel quelle quels quelles qui quoi sa sans se selon ses si sa son sont sous sur ta tandis tellement tes ton tous tout toute toutes très tu un une vers vos votre vous y""".split())


def read_doc(path):
    text = path.read_text(encoding="utf-8-sig")
    parts = text.split("---", 2)
    body = parts[2] if len(parts) == 3 else text
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", body)
    tokens = re.findall(r"[a-z0-9]+|[àâçéèêëîïôûùüÿñæœ]+", body.casefold())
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
    slug: {key: (1 + math.log(count)) * (1 + math.log((len(paths) + 1) / (df[key] + 1)))
           for key, count in features.items()}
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
threshold = 0.16
OUT.parent.mkdir(parents=True, exist_ok=True)
report = {
    "track": "fr", "article_count": len(paths),
    "method": "standard-library TF-IDF over French word unigrams and adjacent bigrams; code, URLs, and Markdown link destinations omitted",
    "candidate_threshold": threshold,
    "candidate_count": sum(pair["cosine"] >= threshold for pair in pairs),
    "top_pairs": pairs[:50],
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
                  "top_pairs": [pair for pair in pairs if pair["cosine"] >= threshold],
                  "shared_exact_paragraphs": len(shared)}, ensure_ascii=False, indent=2))
