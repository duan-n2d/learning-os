---
title: Reading Iceberg and Delta snapshots
summary: Reconstruct two views of a table and separate visibility from file retention.
category: 3 · Lakehouse tables and semantic metrics
level: intermediate
minutes: 6
order: 8
tags: [Iceberg, Delta Lake]
concepts: [data/iceberg, data/delta-lake, data/lakehouse]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/delta-io/delta-examples
  - https://github.com/igorbarinov/awesome-data-engineering
---

# Reading Iceberg and Delta snapshots

Two analysts query the same storage path during a rewrite. One totals 500 cents, the other 1,000. File sizes look healthy. Which files actually belong to the table?

## Objectives

- Reconstruct a consistent file set from an Iceberg snapshot or a Delta table version.
- Explain what a pinned reader needs after a rewrite and why a directory listing is insufficient.

## Concepts

A data file holds rows. Table metadata determines which rows a reader should see. In an **Iceberg** table, metadata identifies a snapshot that leads through a manifest list to manifests describing files. In a **Delta Lake** table, a reader can reconstruct a version using transaction log actions, with checkpoints helping avoid replay from the beginning. Both designs let a reader choose a committed table state.

Here we model whole-file additions and removals only. Some tables also encode row-level deletes. Those require additional metadata handling by a compatible reader. Use a table reader for real queries. The small sets below teach visibility without implementing either storage format.

## Worked example

At the initial commit, files a and b hold 300 and 200 cents. A compaction job writes file c with the same five hundred cents and commits a replacement of a and b. A failed writer leaves an unrelated 900-cent file x. Raw storage now holds 1,900 cents of physical values. An analyst who omits x but globs the other three still double counts the sale.

A reader pinned before compaction needs a and b. A reader opening the new version needs c. Another commit then appends d with 50 cents. Only a reader choosing that later state should see 550.

## Local lab

**Input.** Treat the three explicit sets as the resolved output of Iceberg metadata traversal. Independently replay simplified Delta actions and check agreement after each commit. Indexes here indicate sequence, without assuming the formats share version identifiers.

```python
files = {"a": 300, "b": 200, "c": 500, "x": 900, "d": 50}
snapshots = [{"a", "b"}, {"c"}, {"c", "d"}]
actions = [({"a", "b"}, set()), ({"c"}, {"a", "b"}), ({"d"}, set())]
active = set()
totals = []
for expected, (adds, removes) in zip(snapshots, actions, strict=True):
    assert removes <= active
    active = (active - removes) | adds
    assert active == expected and "x" not in active
    totals.append(sum(files[k] for k in active))
assert totals == [500, 500, 550]
assert sum(files[k] for k in snapshots[0]) == 500
print(totals)
```

**Expected output.** `[500, 500, 550]`. Remove a from the file dictionary and consider the first lookup that fails. A snapshot identifier alone cannot recreate lost bytes.

## Failure mode

Aggressive cleanup can break a long-running reader or a reproducibility promise. Set retention with the longest supported read and replay interval in mind. Save the table identifier, chosen snapshot or version and query definition with each report.

## Check

If the first two totals agree, can we discard their version identifiers?

**Answer.** No. A matching sum can conceal changed rows. Reproducing a specific report requires its actual input state.

## Ghi nhớ

Đọc bảng theo phiên bản đã cam kết. Liệt kê tệp có thể đếm cả bản cũ lẫn bản mới. Muốn đọc lại lịch sử phải còn cả siêu dữ liệu và tệp cần thiết.

## Links

[delta-examples](https://github.com/delta-io/delta-examples) · [awesome-data-engineering](https://github.com/igorbarinov/awesome-data-engineering) (reference-only)

Next → [A semantic contract for repeat buyers](/library/data-ai-roadmap/semantic-repeat-rate)
