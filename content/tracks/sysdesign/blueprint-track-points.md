# System Design blueprint and track points

Status: source blueprint for review; no new path has been seeded. Existing 30 learn articles, four decks and six question banks remain the source inventory. The six levels follow the six current exam domains. Lesson mappings below are organizational proposals and do not assert that every item has passed technical review.

## Level blueprint

| Level | You can… | Entry condition | Existing chapters / lessons | Study hours | Practice hours | Deck / domain / library / learn |
|---|---|---|---|---:|---:|---|
| 1. Request fundamentals and estimation | Trace a new TCP-based HTTPS request and identify which handshakes apply; calculate concurrency with Little's Law using one system boundary; convert DAU to average/peak QPS and estimate raw storage; choose a latency percentile that matches an explicit SLO. | Basic HTTP request/response and arithmetic; no distributed-systems prerequisite. | `01 Nền tảng`: `request-lifecycle`, `latency-throughput`, `napkin-math`. | 0.50 | 2.0 | `sd-foundations-scaling` (foundation cards); `foundations`; no library; 3 learn. |
| 2. Scale and serve traffic | Select vertical vs horizontal scaling from a measured bottleneck; route traffic with health-aware load balancing; explain session placement and cache invalidation boundaries; choose CDN/cache/rate-limit placement for a stated workload. | Level 1 and basic HTTP/API familiarity. | `02 Scaling`: `vertical-horizontal`, `load-balancing`, `stateless`, `caching`, `cdn`; `05 Độ tin cậy`: `rate-limiting`; `07 Bảo mật`: `authentication-authorization`; `04 Giao tiếp`: `apis`. | 1.50 | 3.0 | `sd-foundations-scaling`; domains `scaling` plus referenced `communication`/`reliability` objectives; no library; 8 learn. |
| 3. Model and partition data | Choose SQL/NoSQL from access patterns; read an index/query-plan trade-off; distinguish B-tree and LSM write/read costs; calculate shard placement and replication effects; state the consistency and transaction guarantees required by a workload. | Levels 1–2; basic SQL and keys. | `03 Dữ liệu và lưu trữ`: `sql-nosql`, `indexes`, `storage-engines`, `replication`, `sharding`, `consistent-hashing`, `cap-consistency`, `transactions-isolation`. | 1.75 | 4.0 | `sd-data-storage`; `data`; no library; 8 learn. |
| 4. Connect components and process events | Choose a synchronous API, queue, or pub/sub boundary from delivery and latency needs; explain duplicate delivery and idempotent handling; select batch or stream processing from freshness and volume constraints. | Levels 1–3; basic JSON/API and SQL. | `04 Giao tiếp`: `apis`, `queues`, `pubsub-events`, `batch-stream`. API is introduced as a preview at Level 2 and consolidated here. | 0.75 | 3.0 | `sd-architecture`; `communication`; no library; 4 learn. |
| 5. Design for failure and operations | Set timeout/retry budgets without retry amplification; explain backpressure, circuit breaking and failover limits; define useful logs/metrics/traces and an SLO; choose deployment/rollback safeguards and distinguish redundancy from tested recovery. | Levels 1–4; can read a basic service diagram and API contract. | `05 Độ tin cậy`: `timeouts-retries`, `redundancy-failover`, `observability`, `rate-limiting`; `08 Triển khai`: `cicd-deployments`. | 1.00 | 4.0 | `sd-comm-reliability`; `reliability`; no library; 5 learn. |
| 6. Design and defend a complete system | Produce a capacity estimate, API/data model, architecture diagram, failure plan and SLO for a stated workload; compare at least two viable designs with explicit trade-offs; identify the assumptions that need load testing or vendor-specific verification. | Levels 1–5; all earlier checkpoint projects complete. | `09 Hệ thống hoàn chỉnh`: `design-url-shortener`, `design-news-feed`, `design-chat`, `design-data-pipeline`; integrate `batch-stream` as needed. | 1.00 | 6.0 | `sd-architecture`; `architecture`; no library; 4 learn. |

### Time estimate

The current source declares 355 minutes across 30 learn articles (about 5.9 guided hours). The blueprint allocates 6.5 guided hours, including short transitions and checkpoint review. The proposed learner workload is 22 hours of hands-on practice, separate from guided study. Practice time is a planning estimate, not measured learner data. Existing 30 learn articles contain 233 steps; none are duplicated as new articles by this blueprint.

## Checkpoint and project sequence

Each level should end with a `<chapter>-checkpoint` path lesson, a 10-question domain quiz with an 8/10 pass mark and a 10-minute target, a checklist of six observable outcomes, and a mini-project. Do not add a checkpoint to `path.yaml` until the project input/output and question-bank selection have been verified against the current app schema.

| Level | Checkpoint lesson ID | Mini-project; output and measurable acceptance | Review if below 8/10 |
|---|---|---|---|
| 1 | `foundations-checkpoint` | Estimate a small commerce API from DAU, requests/user, payload size and RTT. Output: calculation sheet plus request timeline. Pass: arithmetic within 5%; all TCP/TLS assumptions explicit; identifies one measurement needed before sizing. | `request-lifecycle`, `latency-throughput`, `napkin-math`. |
| 2 | `scaling-checkpoint` | Extend the commerce API to two app instances with login, cache and static images. Output: request diagram and scaling decision. Pass: handles 3 stated failure/load cases; session remains valid across instances; cache invalidation and CDN boundary are stated. | `vertical-horizontal`, `load-balancing`, `stateless`, `caching`, `cdn`, `rate-limiting`. |
| 3 | `data-checkpoint` | Model products, inventory and orders at the Level 1 peak estimate. Output: schema/access-pattern table and partition/replication note. Pass: all 5 access patterns map to an index or key; consistency and transaction boundary stated; storage estimate within 10%. | `sql-nosql`, `indexes`, `storage-engines`, `replication`, `sharding`, `consistent-hashing`, `cap-consistency`, `transactions-isolation`. |
| 4 | `communication-checkpoint` | Add an order event and asynchronous email/analytics consumers. Output: API contract, event schema and retry/idempotency flow. Pass: duplicate event does not create duplicate business effect; ordering scope, DLQ and freshness target stated. | `apis`, `queues`, `pubsub-events`, `batch-stream`. |
| 5 | `reliability-checkpoint` | Inject a slow database, duplicate message and failed deployment in the existing design. Output: timeout/retry budget, alert and recovery runbook. Pass: bounded retries; one SLO with an observable alert; rollback/recovery is testable and distinguishes RTO/RPO where applicable. | `timeouts-retries`, `redundancy-failover`, `observability`, `rate-limiting`, `cicd-deployments`. |
| 6 | `architecture-checkpoint` | Complete one of URL shortener/news feed/chat using prior project artifacts. Output: diagram, API/data model, capacity sheet, SLO and trade-off memo. Pass: covers 5 required sections; estimates within 10% of a supplied reference solution; names 3 assumptions and 2 load/failure tests. | Revisit the objective-specific learn article and the Level 1–5 checkpoint tied to the missed assumption. |

The final capstone is the same artifact from Level 6, extended with an evaluation plan, request tracing plan and cost report. These are acceptance requirements, not claims that a provider runtime has been exercised.

## Inventory mapping and gaps

- All 30 current learn IDs are mapped above; they remain single-source learn content. API and rate-limiting concepts are intentionally introduced then revisited, not copied into a second article.
- Existing decks: `sd-foundations-scaling` (52), `sd-data-storage` (59), `sd-comm-reliability` (54), `sd-architecture` (46). They are all within the target 25–60 cards/deck. The four exact duplicate-front groups are documented in `duplicate-card-review.md`; no card is archived or merged by this blueprint.
- Existing question banks: foundations (14), scaling (18), data (24), communication (14), reliability (14), architecture (22), total 106. Current aggregate difficulty is 17/62/27 (easy/medium/hard). Proposed target per 100-question representative exam: 25/50/25, with domain mix following current weights. A bank completion target is 10 questions per domain per level checkpoint; each domain already has at least 14, but checkpoint selection/filtering needs a runtime check.
- There is no library content and no registered concept link in the inventoried source. Reuse shared data-engineering concepts (SQL/indexing, transactions, idempotency, queues/streaming, Kafka) through concept links after checking `content/concepts/data/`; do not reproduce the data-eng/Kafka tutorials. Add a `content/concepts/data/` entry only if the shared registry lacks the concept; use `content/concepts/ai/` only for a genuinely AI-specific system-design concept.
- Missing before path acceptance: six checkpoint lessons in app-compatible YAML; per-level question selector tests; semantic audit of all question banks and card fronts; full technical correction/review for 30 learn lessons; 4-card duplicate decision; render the actual path UI; exercise selected protocols and system behavior with reproducible local fixtures; validate current source hashes.

## Outstanding source decisions

1. Four duplicate-front pairs have recommended keep/archive mappings in `duplicate-card-review.md`. No archive/suspension has been applied because the existing review did not establish that all card surfaces hide archived cards or preserve user history safely.
2. Five proposed question stem changes are listed in `bank-completion-id-map.md`; they alter question IDs. They remain proposals because no sysdesign-specific approval to change these IDs is recorded.
3. The foundations HTTPS question still lacks a transport condition in its stem. Its explanation now states the TCP assumption and warns about HTTP/3; a stem correction remains pending approval because stem is the ID anchor.

## Application support added

The track-path checkpoint now launches a domain-filtered 10-question exam with a 10-minute timer and an 80% pass threshold. This uses the existing `domain` filter in `createExam`; optional `time_limit_s` and `pass_pct` overrides are bounded by the Worker. Existing exams without overrides retain their configured defaults. Worker tests check exact domain selection, request count, timer, threshold and both 8/10 pass and 7/10 fail outcomes. The checkpoint CTA is limited to path lessons whose IDs end in `-checkpoint`.

## Source-preserving corrections applied 2026-12-07

- `request-lifecycle`: constrain the handshake model to new TCP connections; distinguish QUIC/HTTP/3; qualify illustrative latency numbers; describe cache hit as skipping this data lookup only; avoid a fixed database latency claim.
- `latency-throughput`: distinguish in-system requests from worker count; state Little's Law stability/boundary assumptions; qualify utilization and tail-latency examples by variability/correlation; avoid equating request p99 with user-level impact.
- `questions/foundations.yaml`: retain the original question stem/ID and clarify the transport assumption in its rationale. This is a partial mitigation, not closure of the stem ambiguity.
