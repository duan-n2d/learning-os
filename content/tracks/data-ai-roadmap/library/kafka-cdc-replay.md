---
title: Kafka offsets and CDC versions
summary: Resolve duplicate, stale and deleted order events across a consumer restart.
category: 2 · Spark, Kafka, CDC and dbt orchestration
level: intermediate
minutes: 6
order: 5
tags: [Kafka, CDC]
concepts: [data/kafka, data/cdc, data/idempotency]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/igorbarinov/awesome-data-engineering
  - https://github.com/DataTalksClub/data-engineering-zoomcamp
---

# Kafka offsets and CDC versions

A consumer restarts after removing order R. Its next delivery says R is paid. Before restoring the order, ask two separate questions. Where did that message sit in the log? Which change to R does it describe?

## Objectives

- Distinguish Kafka partition offsets from source change versions.
- Preserve delete information and recover from repeated deliveries.

## Concepts

Change data capture (CDC) describes modifications to source records. For this exercise each change has a stable order key, a strictly increasing source version per key and a full replacement value or delete marker. Duplicate versions must agree. A partial update stream needs a different reducer because the newest patch may omit earlier fields.

A Kafka offset identifies a record position within a topic partition. With consistent key routing, records for a key can share a partition. The consumer records the **next** offset to read per partition. A later offset can carry an older source change after a producer retry or backfill. Never compare offsets from separate partitions to decide which business value wins.

## Worked example

Offsets 40 and 41 carry R version 7 paid and R version 9 deleted. The consumer stores `(9, deleted)` and crashes before saving offset 42. On restart, reading 40 and 41 again must leave R absent. A delayed version 8 at offset 42 must also lose. The retained version is a tombstone in our state table. The synthetic message explicitly represents deletion and makes no assumptions about a connector's wire format.

## Local lab

**Input.** Replay a complete batch from one partition twice. Track changes to durable state separately from the number of messages read. This in-memory simulation assumes state survives a consumer restart.

```python
batch = [(40, "R", 7, "paid"), (41, "R", 9, None),
         (42, "R", 8, "paid"), (43, "S", 1, "paid")]
state = {}

def apply(rows):
    writes = 0
    for offset, key, v, value in rows:
        if key in state:
            old, prior = state[key]
            if old == v and prior != value:
                raise ValueError("conflicting source version")
            if old >= v:
                continue
        state[key] = (v, value)
        writes += 1
    return writes

assert apply(batch) == 3
assert apply(batch) == 0
visible = [k for k, (_, val) in state.items() if val is not None]
assert state["R"] == (9, None) and visible == ["S"]
print(batch[-1][0] + 1, visible)
```

**Expected output.** `44 ['S']`. Commit that next offset only after persisting all accepted changes. Interrupt the first pass after offset 41 and replay from 40. Only S still needs a write.

Try a duplicate version 9 with the value `"paid"`. It conflicts with the retained delete and must block the checkpoint. This reducer only compares against the latest stored version. To detect contradictory copies of older versions as well, validate each (order, version) group in the retained change log before applying it.

## Failure mode

Deleting the entire state entry for R erases its version barrier. The delayed paid event then resurrects R. Retain a deletion watermark for at least the supported replay horizon and define a rebuild policy for older backfills.

## Check

Does committing offset 44 before persisting S let an idempotent reducer recover automatically?

**Answer.** No. A restart at 44 skips the missing change. Idempotence protects repeated input. It cannot repair input never delivered to the reducer.

## Ghi nhớ

Offset cho biết vị trí đọc trong từng phân vùng. Phiên bản ở nguồn quyết định trạng thái của đơn. Sau khi xóa vẫn cần giữ mốc phiên bản để tránh khôi phục nhầm dữ liệu cũ.

## Links

[awesome-data-engineering](https://github.com/igorbarinov/awesome-data-engineering) · [data-engineering-zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) (reference-only)

Next → [Orchestrating a tested dbt build](/library/data-ai-roadmap/dbt-recovery)
