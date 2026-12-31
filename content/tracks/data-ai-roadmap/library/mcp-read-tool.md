---
title: An agent with a read-only MCP tool
summary: Constrain the proposal, arguments and result of a metric lookup.
category: 7 · AI agents, MCP, multi-agent review and LLMOps
level: advanced
minutes: 6
order: 19
tags: [agents, MCP]
concepts: [ai/agents, ai/mcp, ai/tool-calling]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/microsoft/ai-agents-for-beginners
  - https://github.com/microsoft/mcp-for-beginners
  - https://github.com/microsoft/mcp-for-beginners/blob/main/translations/vi/README.md
---

# An agent with a read-only MCP tool

A learner asks an assistant for the repeat rate. The assistant proposes a metric lookup and then suggests sending the result to everyone. Which part can the application safely support?

## Objectives

- Trace a single tool request across a host, an MCP client and a server.
- Enforce an allowlist on the proposed operation and validate the returned evidence.

## Concepts

An AI agent can select a next step from a goal and observations. The host application controls which steps are available, how many calls may occur and when to stop. In the Model Context Protocol (MCP), a client in the host communicates with a server that can expose tools. The host can discover tool descriptions and input schemas, then request a specific tool by name with structured arguments. Discovery conveys capabilities. Authorization remains a separate decision.

For this task, offer one read-only lookup for one metric, version and cutoff. Reject unknown fields. The server should enforce its own scope even when the host has checked the request. Return counts and a snapshot reference so the host can recompute the rate. Treat tool output as data and reject unsupported results before drafting a response.

## Worked example

A plan proposes `read_metric` for `ru1_conversion_rate_30d` v1 at midnight UTC on March 1. The host finds that exact combination on its allowlist. The server returns snapshot S7 with one repeating buyer and two eligible buyers. The host computes 0.5 and prepares a draft with those counts. An extra argument `publish=true` changes the scope. Reject the entire proposal before dispatch.

## Local lab

**Input.** Model just the authorization and response checks with a local dictionary. No transport, live MCP server or model is required. Each call represents a separate one-step task.

```python
allowed = {"metric": "ru1_conversion_rate_30d", "version": "v1",
           "cutoff": "2026-03-01T00:00:00Z"}
calls = []

def lookup(name, args, result):
    if name != "read_metric" or args != allowed:
        return "denied"
    calls.append(name)
    if not isinstance(result, tuple) or len(result) != 3:
        return "invalid"
    snapshot, n, d = result
    if (snapshot != "S7" or type(n) is not int or type(d) is not int
            or not 0 <= n <= d):
        return "invalid"
    return (n/d if d else None, snapshot)

row = ("S7", 1, 2)
assert lookup("send", allowed, row) == "denied"
assert lookup("read_metric", dict(allowed, publish=True), row) == "denied"
assert calls == []
assert lookup("read_metric", allowed, ("S7", 2)) == "invalid"
assert lookup("read_metric", allowed, ("S7", 3, 2)) == "invalid"
assert lookup("read_metric", allowed, ("S7", 0, 0)) == (None, "S7")
answer = lookup("read_metric", allowed, row)
assert answer == (0.5, "S7")
print(answer)
```

**Expected output.** `(0.5, 'S7')`. Try a different cutoff and verify the call count stays unchanged. The mock assumes a trusted mapping between S7 and the allowed request. A real response needs validated structure and a binding to the requested parameters.

## Failure mode

A tool description might contain instructions to call another tool. Never let returned text extend the allowlist. Stop after the allowed observation and send any proposed external action to a human outside the read path.

## Check

Is `3/2` acceptable because the server returned valid integers?

**Answer.** No. At buyer grain the numerator is a subset of the denominator. Reject inconsistent counts and investigate the snapshot.

## Ghi nhớ

Ứng dụng quyết định quyền gọi công cụ. Kiểm tra tên, tham số, phiên bản dữ liệu và cả tính hợp lý của kết quả. Chỉ đọc số liệu và giữ mọi đề xuất gửi đi cho người duyệt.

## Links

[ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) · [mcp-for-beginners](https://github.com/microsoft/mcp-for-beginners) · [mcp-for-beginners (Tiếng Việt)](https://github.com/microsoft/mcp-for-beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Multi-agent review without a vote](/library/data-ai-roadmap/multi-agent-review)
