---
title: Embedding geometry and vector ranking
summary: Rank toy vectors by direction and inspect what normalization discards.
category: 6 · NLP, embeddings, vector search and RAG
level: advanced
minutes: 6
order: 17
tags: [embeddings, cosine]
concepts: [ai/embeddings, ai/vector-search]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/huggingface/course
  - https://github.com/rasbt/LLMs-from-scratch
---

# Embedding geometry and vector ranking

A search for a repeat-purchase definition returns a long campaign report before the metric glossary. Both mention buyers. Does a larger vector magnitude necessarily indicate a better match?

## Objectives

- Rank the same passages by dot product and cosine similarity.
- Specify a reproducible vector index and a test for retrieval quality.

## Concepts

An embedding maps a text unit to a numerical vector. A learned encoder places queries and passages in a shared comparison space according to its training objective. Our two-dimensional vectors are hand-assigned so you can audit the arithmetic. Their axes represent repeat-purchase relevance and campaign relevance. Real learned dimensions rarely have such convenient labels.

The dot product adds coordinate products. Cosine similarity divides that result by both vector lengths. It measures alignment, discarding magnitude. If both vectors already have unit length the scores coincide. Which ranking to use depends on how the encoder was trained and whether magnitude carries useful information.

Record encoder revision, dimensions, preprocessing, chunk ID, source revision and similarity function with each index. Mixing vectors from different models merely because the lengths match can make distances meaningless.

## Worked example

The query is `(1, 0)`. A definition has vector `(2, 0)`, a campaign report `(4, 3)` and a pricing note `(0, 2)`. Dot products are 2, 4 and 0. The report wins on magnitude. Its length is 5, so its cosine is 4/5. The definition aligns exactly with the query and scores 1. A passage represented by `(0, 0)` has no direction, so flag it for inspection.

## Local lab

**Input.** Score all passages exactly, exclude the zero vector and break score ties by passage ID. Treat the definition as the only relevant passage for this query.

```python
from math import hypot

q = (1, 0)
docs = {"definition": (2, 0), "campaign": (4, 3),
        "price": (0, 2), "empty": (0, 0)}

def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))

def rank(query, cosine):
    if not hypot(*query):
        raise ValueError("query has no direction")
    scores = {}
    for name, v in docs.items():
        if not hypot(*v):
            continue
        scale = hypot(*query)*hypot(*v) if cosine else 1
        scores[name] = dot(query, v)/scale
    return sorted(scores, key=lambda k: (-scores[k], k))

assert rank(q, False)[0] == "campaign"
assert rank(q, True) == ["definition", "campaign", "price"]
assert rank((10, 0), True) == rank(q, True)
print(rank(q, True)[:2])
```

**Expected output.** `['definition', 'campaign']`. At rank one, cosine retrieves the labeled passage while the dot product misses it. At rank two, both contain it. Evaluate more queries before choosing a metric.

## Failure mode

An approximate index might omit the exact nearest neighbor. Compare its top candidates with this kind of exhaustive scan on a small fixed corpus. Then compare both with human relevance labels. Agreement with exact search alone says little about usefulness.

## Check

If the definition vector doubles, does its cosine change?

**Answer.** No. Multiplying by a positive constant scales both the dot product and the length by that constant.

## Ghi nhớ

Cosine đo độ cùng hướng và bỏ qua độ lớn. Hãy kiểm tra véc-tơ rỗng, lưu phiên bản bộ mã hóa và dùng nhãn liên quan để đánh giá kết quả tìm kiếm.

## Links

[course](https://github.com/huggingface/course) · [LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch) (reference-only)

Next → [RAG with verifiable evidence](/library/data-ai-roadmap/rag-evidence)
