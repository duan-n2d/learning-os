---
title: Multi-agent review without a vote
summary: Give a planner and verifier distinct responsibilities and a bounded handoff.
category: 7 · AI agents, MCP, multi-agent review and LLMOps
level: advanced
minutes: 6
order: 20
tags: [multi-agent, approval]
concepts: [ai/agents, ai/structured-output, ai/responsible-ai]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/microsoft/ai-agents-for-beginners
  - https://github.com/microsoft/ai-agents-for-beginners/blob/main/translations/vi/README.md
---

# Multi-agent review without a vote

A planner writes “the repeat rate rose to 75%” and two other agents agree. All three read the same draft. A trusted report shows one repeat among two buyers and no comparison period. How should the team settle this?

## Objectives

- Divide a multi-agent workflow into constrained roles with an explicit handoff.
- Resolve unsupported claims using independent evidence and a bounded retry policy.

## Concepts

A multi-agent design is useful when separation changes the information or authority available to each role. Give the planner a question and an approved list of possible evidence IDs. A reader can return counts through the read-only tool. A verifier independently loads the selected snapshot and checks arithmetic, scope and supported wording. A coordinator limits turns and sends the trace to a human. In a simple workflow one function per role may suffice.

Use a structured handoff containing a case ID, snapshot ID, claimed value and comparison flag. Carry the task identity across retries. The verifier should read authoritative counts independently of the draft. Two agents reading an incorrect summary share the same failure source, even if they produce different explanations.

## Worked example

For case Q7 the only evidence is S7, with counts 1 and 2. A 75% draft fails arithmetic. A revision to 50% fixes the division, but “rose” still claims a comparison without an earlier baseline. Allow one revision. If the second proposal also fails, stop and escalate with both reasons. A correct statement can enter a review queue. Neither route sends a message or updates a record.

## Local lab

**Input.** Each tuple is a proposed handoff. A local verifier holds a separate count table for the case. Use whole percentages because this fixture divides exactly. Test both a failed revision and a supported revision.

```python
evidence = {("Q7", "S7"): (1, 2)}

def verify(draft):
    case, snapshot, percent, trend = draft
    counts = evidence.get((case, snapshot))
    if not counts:
        return "scope"
    n, d = counts
    if not d or percent*d != 100*n:
        return "arithmetic"
    if trend:
        return "missing comparison"
    return "supported"

def coordinate(drafts):
    trace = []
    for draft in drafts[:2]:
        trace.append(verify(draft))
        if trace[-1] == "supported":
            return "human review", trace
    return "escalate", trace

a = ("Q7", "S7", 75, True)
b = ("Q7", "S7", 50, True)
c = ("Q7", "S7", 50, False)
assert coordinate([a, b, c]) == ("escalate", ["arithmetic", "missing comparison"])
assert verify(("Q8", "S7", 50, False)) == "scope"
assert coordinate([a, c])[0] == "human review"
print(coordinate([a, c]))
```

**Expected output.** `('human review', ['arithmetic', 'supported'])`. In the first assertion the correct third draft is deliberately unreachable. Explain the cost and accountability consequences of removing the turn limit.

## Failure mode

A planner might switch to a different authorized case after a rejection. Bind the expected case to the request outside the draft. Here the evidence table is restricted to Q7. A multi-case implementation must enforce that binding explicitly.

## Check

Would adding a second verifier who sees only the planner's answer establish the trend?

**Answer.** No. Establishing a trend requires comparable evidence from another period. Agreement cannot supply that missing observation.

## Ghi nhớ

Phân vai theo bằng chứng và quyền truy cập. Người kiểm tra phải đối chiếu nguồn độc lập. Khi hết số lần sửa, chuyển cho người phụ trách thay vì tiếp tục bỏ phiếu.

## Links

[ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) · [ai-agents-for-beginners (Tiếng Việt)](https://github.com/microsoft/ai-agents-for-beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [LLMOps release decisions from traces](/library/data-ai-roadmap/llmops-regression)
