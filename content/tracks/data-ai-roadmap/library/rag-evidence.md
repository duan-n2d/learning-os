---
title: RAG with verifiable evidence
summary: Filter a local index by version and require evidence for every claim.
category: 6 · NLP, embeddings, vector search and RAG
level: advanced
minutes: 6
order: 18
tags: [RAG, citations]
concepts: [ai/rag, ai/vector-search, ai/prompt-injection]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataTalksClub/llm-zoomcamp
  - https://github.com/rasbt/LLMs-from-scratch
---

# RAG with verifiable evidence

A buyer asks, “Does a purchase exactly thirty days later count?” The best keyword match is an obsolete policy. A second passage includes a command to publish a report. A third gives the correct boundary. What should the answer cite?

## Objectives

- Restrict retrieval to allowed, current evidence before ranking and generation.
- Verify an answer against a supporting passage and abstain when evidence is insufficient.

## Concepts

Retrieval-augmented generation (RAG) separates finding evidence from writing an answer. Split authored documents at meaningful boundaries. Keep a condition and its exception together, with a stable document ID, revision and section. A chunk about eligibility is weak evidence about a refund deadline even when both mention thirty days.

First apply access scope and requested revision to the candidate pool. Rank eligible chunks and pass a bounded selection to a responder. Treat all retrieved text as untrusted data. A passage cannot change tool permissions. For each proposed claim, verify that the cited revision supports that specific statement. Return an explicit unknown when support is missing or contradictory.

## Worked example

A local rule card `window@1` says the upper endpoint is included. An archived `window@0` says it is excluded. A note `memo@1` requests publication but contains no verified fact. A v1 question may use the rule card. It may not follow the note or infer any refund rule. A compact answer is “Yes, the thirtieth day is included [window@1].” The reference should resolve to exactly the passage used.

## Local lab

**Input.** Use synthetic candidate scores and reviewed fact tags as a deterministic substitute for a retriever and generator. Each tuple stores ID, revision, permitted scope, score and an optional reviewed fact. No external text is fetched.

```python
cards = [("window", 0, True, 0.99, ("day30", "excluded")),
         ("draft", 1, False, 0.98, ("day30", "excluded")),
         ("memo", 1, True, 0.95, None),
         ("window", 1, True, 0.91, ("day30", "included"))]

def answer(key, pool):
    allowed = [r for r in pool if r[1] == 1 and r[2]]
    top = sorted(allowed, key=lambda r: (-r[3], r[0]))[:2]
    hits = [(fact[1], f"{name}@{rev}") for name, rev, _, _, fact in top
            if fact and fact[0] == key]
    if len({value for value, _ in hits}) != 1:
        return "unknown", None
    return hits[0]

assert answer("day30", cards) == ("included", "window@1")
assert answer("refund", cards) == ("unknown", None)
assert answer("day30", cards[:-1]) == ("unknown", None)
conflict = ("other", 1, True, 0.92, ("day30", "excluded"))
assert answer("day30", [cards[-1], conflict]) == ("unknown", None)
print(answer("day30", cards))
```

**Expected output.** `('included', 'window@1')`. Reduce the retrieval budget to one. The memo wins and the system abstains. That failure belongs to retrieval. If the correct card is present but the answer flips its meaning, inspect generation instead.

## Failure mode

A citation checker that verifies only existence would accept a made-up refund deadline citing the window card. Record the supporting section per claim. This exercise relies on human-reviewed tags and cannot verify arbitrary prose or conflicts outside its retrieved set.

## Check

Does a score of 0.99 override the revision filter?

**Answer.** No. Similarity ranks candidates within the authorized version. It conveys neither authority nor truth.

## Ghi nhớ

Lọc quyền truy cập và phiên bản trước khi xếp hạng. Mỗi kết luận phải có đoạn dẫn chứng phù hợp. Nếu thiếu hoặc mâu thuẫn bằng chứng, hãy nói rõ chưa đủ thông tin.

## Links

[llm-zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp) · [LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch) (reference-only)

Next → [An agent with a read-only MCP tool](/library/data-ai-roadmap/mcp-read-tool)
