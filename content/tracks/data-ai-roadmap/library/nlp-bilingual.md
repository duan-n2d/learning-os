---
title: NLP for bilingual search
summary: Preserve Vietnamese tone marks and metric names while making equivalent text searchable.
category: 6 · NLP, embeddings, vector search and RAG
level: advanced
minutes: 6
order: 16
tags: [NLP, Vietnamese]
concepts: [ai/embeddings, ai/rag]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/jqhoogland/awesome-language-learning
  - https://github.com/huggingface/course
  - https://github.com/microsoft/AI-For-Beginners
  - https://github.com/microsoft/AI-For-Beginners/blob/main/translations/vi/README.md
---

# NLP for bilingual search

A learner searches for “mua lại” in a bilingual notebook. A visually identical phrase copied from another editor finds nothing. Meanwhile, a search for “ma” matches “má” after an aggressive cleanup. How can we improve recall without losing distinctions?

## Objectives

- Normalize equivalent Unicode spellings while preserving Vietnamese tone marks.
- Build a small, auditable bilingual query expansion and keep a metric ID intact.

## Concepts

Natural language processing (NLP) often begins with turning text into comparable units. The same displayed character may be stored as one code point or a base letter followed by combining marks. Unicode NFC brings canonically equivalent sequences into a common form. Case folding removes many case distinctions. Preserve the original passage alongside the normalized form for accurate quotes.

A tokenizer then selects units for lookup. Whitespace splitting is convenient for this exercise but separates a Vietnamese phrase into syllables. A glossary can map a reviewed phrase to a concept ID. A learned subword tokenizer might divide a long identifier into multiple tokens. Keep an exact-match field for identifiers such as `ru1_conversion_rate_30d` when building a search index.

## Worked example

Treat “mua lại” and “repeat purchase” as aliases in a retail glossary. In another context “mua lại” could describe acquiring a company. Scope the mapping to retail and store the full original sentence. In a language notebook, write “Người mua có mua lại trong 30 ngày không?” on one side and “Did the buyer make another purchase within 30 days?” on the other. Cover the English side and paraphrase from memory before checking.

## Local lab

**Input.** Generate a decomposed copy of the Vietnamese query and keep an unrelated tone pair as a negative control. Test a glossary that accepts only complete phrases.

```python
import unicodedata as ud

def normalize(text):
    return ud.normalize("NFC", " ".join(text.casefold().split()))

phrase = "mua lại"
alternate = ud.normalize("NFD", phrase)
glossary = {"mua lại": "repeat", "repeat purchase": "repeat"}
metric = "ru1_conversion_rate_30d"

def concept(text):
    return glossary.get(normalize(text))

assert alternate != phrase and normalize(alternate) == phrase
assert concept(alternate) == concept(" Repeat   Purchase ") == "repeat"
assert normalize("ma") != normalize("má")
assert concept("mua lại công ty") is None
assert normalize("Tra " + metric).split()[-1] == metric
print(concept(alternate), normalize("MÁ"))
```

**Expected output.** `repeat má`. Add a glossary entry for “đơn đã hủy” and its English equivalent “canceled order”. Write one valid example and one sentence where the new alias should stay inactive. Have a bilingual reader review both.

## Failure mode

Stripping every mark makes distinct words collide. Blind substring replacement also changes longer phrases. Track false matches separately from missed matches and store the normalization version with the index.

## Check

Why apply the same normalization to documents and queries?

**Answer.** An exact index compares keys. Normalizing only the query leaves differently encoded passages stored under keys that the query can never reach.

## Ghi nhớ

Chuẩn hóa Unicode để các cách mã hóa tương đương khớp nhau, nhưng vẫn giữ dấu tiếng Việt. Ôn cả cụm từ trong ngữ cảnh và kiểm tra ví dụ dễ gây hiểu nhầm.

## Links

[awesome-language-learning](https://github.com/jqhoogland/awesome-language-learning) · [course](https://github.com/huggingface/course) · [AI-For-Beginners](https://github.com/microsoft/AI-For-Beginners) · [AI-For-Beginners (Tiếng Việt)](https://github.com/microsoft/AI-For-Beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Embedding geometry and vector ranking](/library/data-ai-roadmap/embedding-ranking)
