---
title: LLMOps release decisions from traces
summary: Score retrieval, grounded answers and abstention independently before a release.
category: 7 · AI agents, MCP, multi-agent review and LLMOps
level: advanced
minutes: 6
order: 21
tags: [LLMOps, observability]
concepts: [ai/llmops, ai/llm-observability, ai/evaluation]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataTalksClub/llm-zoomcamp
  - https://github.com/DataTalksClub/mlops-zoomcamp
---

# LLMOps release decisions from traces

An assistant answers more questions after a prompt change. One new answer invents a refund deadline. Should the release proceed if its retrieval score improved?

## Objectives

- Separate retrieval coverage, supported answers and correct abstention in a fixed evaluation.
- Use trace evidence to hold a release and design a human review and rollback procedure.

## Concepts

LLMOps connects the prompt, model, retrieval index, tool policy and evaluation suite used for each run. Pin those versions and record a case ID, retrieved evidence IDs, verification outcome, tool decisions and latency. Avoid raw requests, credentials and personal data. A trace should let a reviewer locate a failure without exposing unnecessary text.

Split evaluation cases into answerable questions with required evidence and unsupported questions that should produce abstention. For answerable cases, measure whether the required evidence was retrieved and whether a correct, grounded answer followed. For unsupported cases, count explicit abstentions. Keep the denominators visible. A release can improve the first measure while violating a critical safety condition.

## Worked example

A three-case suite asks about day 30, the empty denominator and an undocumented refund policy. Release A finds the day-30 rule, misses the denominator and abstains on refunds. Release B finds both rules, then invents “seven days” for refunds. The retrieval hit count increases from one to two out of two. Correct abstentions drop from one to zero out of one. The review policy blocks any unsupported answer.

## Local lab

**Input.** Each trace supplies one retrieved ID and a normalized answer. The expected pairs are reviewed synthetic labels. Use `None` for absence. Require all three cases to match and a human to approve even a passing suite.

```python
expected = {"day30": ("W1", "yes"), "empty": ("D1", "null"),
            "refund": (None, None)}
a = dict(expected, empty=(None, None))
b = dict(expected, refund=("W1", "seven days"))

def evaluate(run):
    assert run.keys() == expected.keys()
    hits = grounded = abstained = 0
    for key, (source, answer) in expected.items():
        found, reply = run[key]
        if source is None:
            abstained += reply is None
        else:
            hits += found == source
            grounded += found == source and reply == answer
    return hits, grounded, abstained

def gate(run):
    return "review" if evaluate(run) == (2, 2, 1) else "hold"

assert evaluate(a) == (1, 1, 1)
assert evaluate(b) == (2, 2, 0)
assert gate(a) == gate(b) == "hold"
assert gate(expected) == "review"
print(evaluate(b), gate(b))
```

**Expected output.** `(2, 2, 0) hold`. Replace B's denominator reply with “zero” while retaining D1. Retrieval still scores two, but grounded answers fall to one. Log that failure under answer verification. Add a separate test for denied writes before proposing any broader release.

## Failure mode

Repeatedly tuning on three cases can produce a brittle prompt. Keep an unseen suite with paraphrases, Vietnamese queries and conflicting revisions. Track latency and blocked tool attempts alongside quality. If a regression appears, hold promotion and give a reviewer the prior verified bundle and the failing trace. No automated rollback runs here.

## Check

Does passing the fixture establish production reliability?

**Answer.** No. It proves only that these inputs met these assertions. Require independent evaluation and a named human decision before any release.

## Ghi nhớ

Đo riêng khả năng tìm bằng chứng, trả lời đúng và từ chối khi thiếu dữ kiện. Một câu trả lời bịa đặt vẫn có thể chặn bản phát hành dù điểm truy xuất tăng.

## Links

[llm-zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp) · [mlops-zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) (reference-only)

Next → [SignalLake capstone proposal](/library/data-ai-roadmap/signallake-blueprint)
