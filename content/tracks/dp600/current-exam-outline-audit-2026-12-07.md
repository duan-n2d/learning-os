# DP-600 current exam outline audit - 2026-12-07

## Basis and limits

Use Microsoft Learn's English study guide, **Skills measured as of October 19, 2026**: <https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-600>. Microsoft lists three exam groups: Maintain a data analytics solution (25-30%), Prepare data (45-50%), and Implement and manage semantic models (25-30%). The source page says its bullets illustrate assessment and related topics may also appear. It was last updated November 17, 2026 when checked on December 7, 2026.

The app's 27/47/26 weights are internal values that fit those official ranges; they are not exact Microsoft percentages. This is an objective-to-source inventory, not a claim that each source has passed its pending technical/factual review. No deck, question, path, or ID was changed for this audit.

## Objective coverage map

| Current objective | Existing source candidates | Initial coverage | Review/action |
|---|---|---|---|
| Maintain - workspace/item access; row/column/object/file controls; sensitivity labels; endorsement | `dp600-security-governance`, `dp600-onelake-workspaces`; `rls-ols-security`; `sensitivity-labels-endorsement`; `workspace-roles-item-permissions`; `rls-ols-cls` | Broad, but verify file-level access and endorsement separately from sensitivity labels | Review each question/example against object type and effective identity; do not equate endorsement or labels with access control |
| Maintain - workspace Git, PBIP, deployment pipelines | `dp600-lifecycle-devops`; `deployment-pipelines-git`; `git-deployment-pipelines`; learn `deployment-pipelines-git` | Broad | Verify PBIP/project-file coverage, supported Git limitations, deployment stages/rules, and impact analysis |
| Maintain - dependency impact across lakehouse, warehouse, dataflows, semantic models | `dp600-lifecycle-devops`; `git-deployment-pipelines`; `dataflows-pipelines-notebooks`; learn `deployment-pipelines-git` | Partial | Explicitly test dependency direction and downstream-impact evidence across all four item classes |
| Maintain - XMLA endpoint; reusable `.pbit`, `.pbids`, shared semantic models | `dp600-lifecycle-devops`, `dp600-semantic-model-design`; `xmla-external-tools`; `semantic-storage-modes-direct-lake` | Partial | Verify licensing/capacity, endpoint mode, permissions, and reusable asset distinctions from current docs |
| Prepare - connections; OneLake catalog and Real-Time hub; ingest/access; choose stores | `dp600-onelake-workspaces`, `dp600-rti-kql`, `dp600-dataflows-powerquery`, `dp600-lakehouse-delta`; `onelake-shortcuts`, `lakehouse-warehouse-eventhouse`, `dataflows-pipelines-notebooks`; learn `fabric-architecture-onelake`, `lakehouse-vs-warehouse`, `dataflow-pipeline-notebook` | Broad; changing product names/UI need dated checks | Verify OneLake catalog vs Real-Time hub roles, access vs ingestion, and when lakehouse/warehouse/eventhouse is appropriate |
| Prepare - OneLake integration for Eventhouse and semantic models | `dp600-onelake-workspaces`, `dp600-rti-kql`, `dp600-semantic-model-design`; `onelake-shortcuts`, `lakehouse-warehouse-eventhouse`, `semantic-storage-modes-direct-lake`; learn `fabric-architecture-onelake`, `direct-lake-fallback` | Partial | Verify which integration is supported for each item type and distinguish shortcut/OneLake availability from model storage mode |
| Prepare - views, functions, stored procedures; enrich columns/tables; star schema; denormalize/aggregate; merge/join; duplicates/missing/nulls; types/filter | `dp600-warehouse-tsql`, `dp600-dataflows-powerquery`, `dp600-pipelines-notebooks`, `dp600-lakehouse-delta`; `tsql-warehouse`, `power-query-m-essentials`, `pyspark-essentials`, `star-schema-design`; learn `dataflow-pipeline-notebook`, `lakehouse-vs-warehouse`, `medallion-in-fabric`, `star-schema-semantic-model` | Broad, but SQL, M, and PySpark examples must retain their engine-specific semantics | Verify T-SQL procedure/view/function scope, M vs Spark behavior, null/missing/duplicate distinctions, and join fan-out with runnable fixtures |
| Prepare - select/filter/aggregate using Visual query editor, SQL, KQL, DAX | `dp600-dataflows-powerquery`, `dp600-warehouse-tsql`, `dp600-rti-kql`, `dp600-dax`; `power-query-m-essentials`, `tsql-warehouse`, `kql-real-time-intelligence`, `dax-filter-context-calculate`, `dax-time-intelligence` | Partial for Visual query editor; broad for languages | Add/verify one end-to-end Visual query editor task and separate it from Power Query M and SQL query surfaces |
| Semantic - storage mode, star schema, bridge and many-to-many relationships | `dp600-semantic-model-design`, `dp600-lakehouse-delta`; `semantic-storage-modes-direct-lake`, `star-schema-design`; learn `direct-lake-fallback`, `star-schema-semantic-model` | Broad | Verify bridge vs direct many-to-many tradeoffs, relationship direction, and storage-mode constraints |
| Semantic - DAX variables, iterators, table filters, windowing, information functions | `dp600-dax`; `dax-filter-context-calculate`, `dax-time-intelligence`; learn `star-schema-semantic-model` | Partial: current content is strongest on filter context/time intelligence | Inventory explicit window and information functions; add focused examples if source evidence confirms a gap |
| Semantic - calculation groups, dynamic format strings, field parameters | `dp600-dax`, `dp600-semantic-model-design`; `calculation-groups` | Partial | Ensure field parameters and dynamic format strings have distinct objectives and examples, not a single vague -advanced DAX- item |
| Semantic - large semantic model storage format; composite models | `dp600-semantic-model-design`, `dp600-performance-monitoring`; `semantic-storage-modes-direct-lake`, `performance-tuning`, `xmla-external-tools` | Partial | Verify capacity/format prerequisites and distinguish composite models from Direct Lake fallback |
| Semantic - query/visual and DAX performance; Direct Lake fallback/refresh; OneLake vs SQL endpoint; incremental refresh | `dp600-performance-monitoring`, `dp600-semantic-model-design`, `dp600-lakehouse-delta`; `performance-tuning`, `semantic-storage-modes-direct-lake`, `incremental-refresh-aggregations`; learn `direct-lake-fallback` | Broad | Recheck current fallback conditions, refresh behavior, Direct Lake variants, and incremental refresh constraints with current Microsoft docs |

## Coverage findings

1. The existing 11 decks, 22 library articles, 8 learn lessons, and 148 questions already span most named skills. The work is mostly precise coverage verification and correction, not a new course from scratch.
2. Highest-confidence likely gaps to test against source are: a Visual query editor task; explicit OneLake integration coverage by Eventhouse vs semantic model; explicit file-level controls; explicit PBIP/reusable `.pbit`/`.pbids` coverage; and DAX window/information functions.
3. Topic presence is not enough for acceptance: each candidate must have a distinct, current task, a usable example, and appropriate difficulty/domain. The 10 question duplicate clusters and 11 deck duplicate clusters recorded in `semantic-duplicate-review.md` still need per-item semantic decisions before any retirement.
4. Existing archived/de-duplicated alternatives must not be removed merely to satisfy similarity scores. Keep concepts that assess a distinct choice or failure mode; preserve history and IDs unless a separately approved migration applies.

## Next review sequence

1. Verify each objective against the actual fronts/backs/examples and lesson steps, using current primary Microsoft documentation.
2. Complete keeper/archive decisions for each of the 11 deck clusters and 10 question clusters; retain old-to-new mapping for every authorized changed stem.
3. Build a per-objective count and difficulty matrix from unique live items, then add only objectively missing coverage.
4. Run relevant local practice fixtures and all-source render/validators. This does not substitute for a live Fabric workspace test, which remains unverified.

## Receipt

- Official source: Microsoft Learn DP-600 study guide above, skills measured as of 2026-10-19; page opened 2026-12-07.
- Repo snapshot: `track.yaml`, 11 decks, 8 learn, 22 library, 8 question files; initial inventory at `inventory-review.md`.
- Source edits and seed: none.
- Track remains incomplete; this audit does not mark `full_track_review_complete`.
