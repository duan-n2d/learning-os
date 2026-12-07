"""Build reviewed B5 question banks from authored scenarios; no random wording."""
from __future__ import annotations

from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

# Each row: stem, correct option(s), three distractors or two for multi, explanation.
MONITORING = [
    ("At 06:00 UTC, 98 of 100 expected partitions arrived. Which measure is 98%?", "Arrival completeness", ["Query latency", "Invalid-row rate", "Cost per run"], "Completeness compares arrived expected partitions with the expected partition count."),
    ("A batch evaluated zero rows because its source was empty. What should its validity rate be?", "Unknown or not measurable for this window", ["0% invalid", "100% valid", "The previous batch's rate copied as current"], "The denominator is zero, so the rate is undefined; copying an old value hides the missing observation."),
    ("A 1,000-row input produced 970 accepted, 10 rejected, 15 duplicates, and 5 intentionally excluded rows. What is the reconciliation result?", "All 1,000 rows are accounted for", ["Five rows are missing", "The target must contain 1,000 rows", "Rejected and excluded must be merged before checking"], "970 + 10 + 15 + 5 = 1,000. Target rows may be fewer because rejected, duplicate, and excluded records are not accepted."),
    ("A freshness alert fires after one 15-minute breach. Which configuration defines when it clears?", "An explicit recovery condition", ["The next dashboard refresh", "A larger cluster size", "The end of the calendar month"], "An alert needs a defined recovery rule, such as two consecutive on-time windows."),
    ("A billing query is denied because the analyst lacks system-table permission. What should the report show?", "Cost attribution unavailable to this identity", ["Cost is zero", "No workload incurred usage", "Use the prior month's amount as today's amount"], "Permission failure means the value is unobserved, not zero."),
    ("Two daily validity rates are 50% of 2 rows and 90% of 1,000 rows. How should the monthly rate be calculated?", "Sum invalid rows and divide by sum evaluated rows", ["Average the two daily percentages equally", "Use only the latest day", "Choose the larger daily percentage"], "A combined rate must be weighted by each day's denominator."),
    ("A reconciliation has matching totals but expected keys {A,B,C} and actual keys {A,B,D}. Which conclusion is correct?", "Counts match but key-level reconciliation fails", ["The target is correct because totals match", "Only the source count needs checking", "D must be renamed to C without investigation"], "Equal counts can conceal one missing and one unexpected key."),
    ("A critical freshness page repeats every minute for the same breached batch. Which field helps deduplicate notifications?", "A stable incident key such as pipeline and SLA window", ["A random UUID generated for every notification", "The current dashboard color", "The cluster's display name only"], "A stable key groups repeated evaluations of one underlying incident."),
    ("One late partition causes a warning; two consecutive missed SLA windows page the owner. What distinguishes the two alert levels?", "Severity and consecutive-breach policy", ["The number of columns in the output", "The warehouse name", "Whether the source is CSV or JSON"], "Threshold and duration policies distinguish warning from paging severity."),
    ("A query is linked from a job run with several SQL tasks. What best identifies the exact query execution?", "The statement ID together with its workspace", ["The job name alone", "The table owner", "The dashboard title"], "A statement ID and workspace identify the execution for query-history/profile investigation."),
    ("A query-history record is not visible 10 minutes after a run. What should the investigator do first?", "Check delivery delay, supported workload scope, region, and access", ["Conclude the query never ran", "Delete the job checkpoint", "Report query duration as zero"], "Availability and visibility may depend on delivery timing, scope, region, and permissions."),
    ("A query owner wants a profile but is not the query owner. Which prerequisite may allow access?", "CAN MONITOR permission on the executing SQL warehouse", ["Ownership of every source table", "A cluster tag named monitor", "SELECT on system.billing.usage"], "Query-profile access can require query ownership or the relevant warehouse monitoring permission."),
    ("A pipeline dashboard reports 1% invalid rows, but the source delivered only 20 of 200 expected files. Which separate signal is missing?", "Freshness/completeness of expected input", ["A second invalid-row metric with the same denominator", "Photon utilization", "The number of table grants"], "A validity rate over delivered rows does not show whether expected input arrived."),
    ("A report combines accepted rows and quarantined rows as 'good output'. Which correction preserves the contract?", "Report accepted and quarantined counts separately", ["Rename quarantine to accepted", "Drop invalid rows before counting them", "Use the target row count as every metric denominator"], "Quarantine records are not accepted output and must remain separately visible."),
    ("A replay processes the same batch twice and target counts remain constant. Which additional check best supports idempotency?", "Compare target key set and latest values before and after replay", ["Compare only physical file counts", "Check that a job run ID changed", "Confirm the second run took less time"], "Idempotency is about unchanged logical state, not physical commits or duration."),
    ("A dashboard shows 0 invalid rows, but the validation task failed before evaluating input. What is the correct interpretation?", "The metric is missing or invalid because evaluation did not complete", ["The source is proven clean", "The failure confirms a 0% invalid rate", "The target should be overwritten with an empty table"], "A failed evaluator cannot establish a measured zero."),
    ("For an incident timeline, which identifiers most directly connect a task attempt to SQL profile evidence?", "Job run/task attempt and statement ID", ["Catalog and schema names only", "Source filename and table owner only", "Billing SKU and custom tag only"], "Run/task identifiers locate the attempt; statement ID connects the SQL execution to its profile."),
    ("A batch has 1,200 raw rows, 1,150 accepted, 20 rejected, 25 duplicate, and 5 excluded. What is the discrepancy?", "There is no discrepancy; all 1,200 rows are categorized", ["Five input rows are unaccounted for", "Five target rows are extra", "The duplicate count should be subtracted twice"], "1,150 + 20 + 25 + 5 = 1,200, so every raw row is accounted for."),
    ("A source file arrives after its event-time window but before the job runs. Which metric should identify the SLA risk?", "Freshness measured against the agreed event/arrival-time objective", ["Invalid-row rate", "List-price cost", "Number of query operators"], "Freshness must name its clock and objective; late arrival can breach freshness even when processing succeeds."),
    ("A rate is defined as rejected rows divided by raw rows. A new policy intentionally excludes 100 rows before validation. What should the metric owner do?", "Document the denominator policy and report excluded rows separately", ["Silently remove excluded rows from the numerator and denominator", "Count exclusions as accepted", "Keep the old percentage without stating the changed population"], "A changed population changes rate meaning; the numerator and denominator contract must be explicit."),
    ("A cost dashboard joins usage to the latest price row, even for usage from six months ago. What is the flaw?", "The price may not be effective for the usage interval", ["Usage quantities cannot be summed", "Workspace IDs are not useful", "A list price is always the final invoice amount"], "Cost estimates should use the price effective for that SKU and time; list price may differ from contracted billing."),
    ("A team added `project=alpha` tags today and expects yesterday's billing rows to be labeled. What is the correct expectation?", "Historical usage may remain unattributed because tags are captured with usage", ["All old usage is retagged automatically", "Only SQL statements receive tags", "The price table supplies the missing project tag"], "Tags generally describe compute when usage occurs; later tagging does not retroactively label old records."),
    ("A daily billing report uses `usage_date <= end_date` and the next report begins at `usage_date >= end_date`. What can happen?", "The boundary date can be counted twice", ["The boundary date is always omitted", "Usage units change at midnight", "The table deduplicates all report queries"], "Half-open intervals such as start-inclusive/end-exclusive avoid overlapping boundary dates."),
    ("Which fields make a usage summary auditable before estimating dollars?", ["Usage quantity and unit", "Bounded time interval and product/SKU", "Identity/workspace attribution and price assumptions"], ["Dashboard color and row order", "Cluster nickname only"], "Units, time scope, resource attribution, and price assumptions are needed to interpret usage and any estimate."),
    ("A query profile shows 70 seconds queued and 20 seconds executing. Which conclusion is supported?", "Queue time dominates this observed elapsed time", ["A SQL operator consumed all 90 seconds", "The query needs a broadcast hint", "The data layout is proven optimal"], "Separate queue/startup from execution before attributing the delay to SQL operators."),
    ("An incident report says 'the source caused the drop' but has only a lower target count. What should be added?", "Observed evidence and a falsifiable test for the source hypothesis", ["A larger compute recommendation", "A final conclusion without source counts", "A screenshot of the job's green status"], "A target count alone does not identify cause; compare source, accepted, rejected, and target evidence."),
    ("A service principal's read appears in audit evidence, but the team cannot correlate it to a job. Which join keys should be sought?", "Principal, timestamp, workspace, job/run, and statement or request identifiers", ["The table's display label only", "A cost total without an interval", "The number of rows in the dashboard"], "Correlating identity and execution identifiers narrows which workload performed the read."),
    ("A high invalid-row percentage is based on only 2 evaluated records. What should accompany the percentage?", "The numerator, denominator, and sample size", ["Only the rounded percentage", "A claim that the whole source is invalid", "The cluster's autoscaling range"], "Small denominators can make a rate unstable; counts and population size provide context."),
    ("Which alert should fire when telemetry stops arriving but no breach value can be computed?", ["A telemetry-availability alert", "A data-quality alert stating zero failures"], ["No alert because the metric value is absent", "A cost alert based on the previous value", "A recovery notification"], "Missing telemetry is distinct from a measured threshold breach and needs its own signal."),
    ("A multi-workspace usage report sums `usage_quantity` across DBU-hours and GB-hours. What must change?", "Group quantities by their unit or convert with a valid documented conversion", ["Rename every unit to DBU", "Average all quantities", "Drop the unit column"], "Different units cannot be meaningfully added without a valid conversion."),
    ("An on-time alert uses processing completion time, but the SLA is defined by source arrival time. What is wrong?", "The metric clock does not match the SLA contract", ["The alert has too many labels", "The query profile is unavailable", "The source has too many columns"], "The measured timestamp must match the operational objective being enforced."),
    ("A batch contains a late update with a higher business version but an older event timestamp. What should reconciliation inspect?", "The defined ordering/version rule and resulting latest-state value", ["Only the physical file creation time", "Whether the notebook was restarted", "The count of query-profile operators"], "Latest-state correctness depends on the documented ordering key, not an assumed timestamp."),
    ("A cost estimate joins one usage row to multiple overlapping price records. What is the likely consequence?", "Usage may be multiplied and cost overstated", ["Usage becomes zero", "The query history is deleted", "The workspace binding becomes read-only"], "Price validity intervals should select one applicable price per usage record."),
    ("A dashboard rounds 0.4% invalid to 0%. What is the safest presentation?", "Show the numerator/denominator and sufficient precision or a small-count warning", ["Label the result as no invalid rows", "Remove the denominator", "Replace it with the prior week's rate"], "Rounding can hide nonzero failures; retain raw counts and meaningful precision."),
    ("An investigator sees a new query-history record but cannot open its profile from another workspace. What should be checked?", "Whether the user is in the record's workspace and has the required access", ["Whether the table uses a bronze layer", "Whether tags are alphabetically sorted", "Whether the result has an even row count"], "Profile navigation can be scoped to the workspace associated with the statement and access permissions."),
    ("A job's retry succeeded, but the first attempt wrote partial output. Which monitoring check is most important?", "Reconcile logical target state and side effects across attempts", ["Count only successful attempts", "Assume retries are exactly once for every external effect", "Compare cluster names"], "Retry success does not prove partial writes or external side effects were undone."),
    ("A legal hold delays deletion of one audit row while other eligible records are erased. Which status report is accurate?", "Report completed scope and the held exception separately", ["Mark all erasure work incomplete without details", "Claim all data was physically purged", "Delete the evidence of the exception"], "Scoped status preserves the completed work and explicitly identifies the retained exception."),
    ("A source-to-target count is short by 12, and quarantine contains 12 rows. What else is needed before closing reconciliation?", "Verify those exact 12 source keys appear in quarantine with reasons", ["Accept the count match without examining records", "Move all quarantine rows to the target", "Compare only total storage bytes"], "Matching totals are necessary but key-level identity and reason checks establish where the records went."),
    ("A percentile latency alert is based on one query per hour. What concern should be stated?", "The sample may be too small or unstable for that percentile", ["Percentiles cannot be used for latency", "The query must be broadcast", "Billing tags are missing"], "Percentile interpretation depends on a sufficient and representative sample."),
    ("A cost report cannot read `system.billing.usage` but can read job-run metadata. Which statement is defensible?", "Report job activity and mark billable usage/cost as unavailable", ["Infer exact dollars from run duration", "Report zero billing usage", "Copy the prior day's cost"], "Run metadata alone does not establish usage quantity or billable cost."),
    ("A pipeline has per-run alerts but 40 duplicate pages for one incident. Which design change helps?", "Deduplicate by stable pipeline/window/condition and define repeat cadence", ["Generate a random key for each evaluation", "Remove the recovery rule", "Increase the metric denominator"], "Stable incident identity plus repeat policy prevents alert storms without hiding sustained breaches."),
    ("An incident timeline mixes UTC job events with local-time source logs. What should be done before ordering events?", "Normalize timestamps with timezone and clock-source information", ["Sort by displayed string", "Discard timestamps and use row count", "Assume all systems use the same timezone"], "Time-zone and clock differences can reverse the apparent event sequence."),
    ("A newly deployed monitor changes the denominator from all raw rows to only parsed rows. What evidence is needed to compare its trend?", "A versioned metric definition and an overlap/recalculation window", ["A new dashboard title only", "The current cluster size", "The latest cost total"], "Changing the denominator changes the metric; trend comparison needs a documented definition transition."),
    ("A reconciliation job reports accepted + rejected = raw but ignores duplicates and exclusions. What is the issue?", "The accounting equation omits known categories and may conceal rows", ["Duplicates are never part of reconciliation", "Raw count should be replaced by target count", "Only invalid rows need accounting"], "Every input category must be represented exactly once in the reconciliation contract."),
    ("A query profile shows high scan bytes but few output rows. Which next check is most relevant?", "Filter selectivity, file statistics, and files scanned for the predicate", ["Whether the job name contains 'optimize'", "Whether the user owns the catalog", "The dashboard refresh color"], "High scan with few output rows suggests investigating predicate selectivity and data skipping."),
    ("A billing summary labels list-price estimate as final invoice cost. What qualification is missing?", "Contractual discounts, credits, and billing adjustments may differ from list price", ["The query statement ID", "The table's row key", "The source file format"], "List-price estimates are not necessarily final invoiced amounts."),
    ("The same source batch replays with unchanged row count but a changed checksum. What should be concluded?", "Logical output changed; replay is not proven idempotent", ["Replay passed because the count matches", "The checksum should be ignored", "The target is necessarily faster"], "A changed checksum indicates different values or key distribution despite equal totals."),
    ("An alert threshold is set at exactly 15 minutes with minute-level sampling and clock jitter. Which safeguard is useful?", "A documented tolerance or consecutive-window rule", ["A lower query timeout", "An unbounded retry loop", "A broader catalog grant"], "Tolerance and sustained-breach logic reduce false pages from boundary jitter."),
]

OPTIMIZATION = [
    ("A query has a 70-second queue wait and a 20-second execution. Which area dominates the observed delay?", "Queueing", ["The join operator", "File compaction", "Result checksum"], "The measured breakdown attributes most elapsed time to queueing, not SQL execution."),
    ("Which comparison best isolates a query rewrite's effect?", "Same snapshot, semantics, identity, compute/config, with one SQL change", ["Different day of data and a larger warehouse", "Change SQL and permissions together", "Compare only the fastest run"], "Hold other conditions constant and change one factor."),
    ("A warm query takes 4 seconds while a cold-start run takes 40 seconds. How should results be reported?", "Separate cold-start and warm measurements", ["Average them without labels", "Report only the 4-second run", "Call startup time query execution"], "Cold and warm runs answer different operational questions."),
    ("Three comparable baseline runs take 10, 11, and 30 seconds. Which summary resists the single outlier?", "Median and range, with the outlier retained for investigation", ["Fastest time only", "Mean without the raw runs", "The expected SLA"], "Median and range provide a robust summary without hiding the outlier."),
    ("A rewritten join is faster but returns 4% fewer keys. What is the result?", "It fails correctness and cannot be accepted as an optimization", ["It passes because elapsed time improved", "It passes if the count is close", "It needs only a larger cluster"], "Equivalent output is a gate for performance claims."),
    ("A filtered dimension is 40 MB, but a many-to-many join expands it to 2 GB. What should be checked before broadcast?", "Actual build-side size after filtering/join preparation and memory headroom", ["Only the unfiltered table's catalog size", "The number of SQL lines", "The table owner's title"], "Broadcast suitability depends on the actual build side and available memory."),
    ("A join produces 40 million rows from two 1-million-row inputs. Which investigation is most relevant?", "Key multiplicity and join cardinality", ["Dashboard color", "Billing date format", "Whether the query uses uppercase SQL"], "Unexpected expansion often comes from duplicate join keys or many-to-many semantics."),
    ("A physical plan shows a broadcast join, but the profile shows memory pressure and spill. What is the safest conclusion?", "The broadcast strategy may be unsuitable under actual runtime conditions", ["Broadcast is always optimal", "The output is automatically correct", "The query needs more columns"], "Runtime memory evidence can outweigh an assumed benefit from avoiding a shuffle."),
    ("A selective predicate scans nearly every file. Which evidence should be examined first?", "Predicate pattern, file statistics, and files/bytes scanned", ["The name of the target table", "The notebook language", "The number of groups in the dashboard"], "Data skipping effectiveness depends on predicate and file-statistics alignment."),
    ("A team wants to cluster by a column used only once a year. What trade-off should be considered?", "Rare query benefit versus rewrite and ongoing maintenance cost", ["Clustering is free after creation", "Column cardinality alone guarantees improvement", "The query profile can be skipped"], "Layout decisions should reflect workload frequency and maintenance cost."),
    ("A small table is broadcast in a test but production has 200 concurrent queries. What additional factor matters?", "Concurrency and aggregate memory pressure", ["The test's SQL formatting", "The table's display name", "The current calendar month"], "Per-query suitability can change under concurrent resource pressure."),
    ("A query profile reports many scanned files but few matching rows. Which change should be tested against a baseline?", "A layout/statistics adjustment aligned to the stable filter predicates", ["A wider SELECT list", "A random repartition", "A different user's permissions"], "A selective filter with broad scans motivates a measured data-skipping/layout hypothesis."),
    ("An optimization test changes SQL and warehouse size simultaneously. What can the result establish?", "Only the combined change's outcome, not either factor's individual effect", ["The SQL rewrite alone caused the difference", "The warehouse size alone caused the difference", "Nothing about correctness can be checked"], "Changing two variables confounds attribution."),
    ("Which output check is stronger than comparing only total row count?", "Compare key sets and value checksums or business aggregates", ["Compare query text length", "Compare warehouse names", "Compare file modification time only"], "Equal counts can hide substituted keys or changed values."),
    ("A table rewrite improves one dashboard but slows three batch jobs. What should guide the decision?", "Workload-level benefit, cost, concurrency, and agreed objectives", ["Keep the change because one query improved", "Keep the change because the table is smaller", "Ignore the batch jobs"], "Optimization should account for the workload portfolio, not one query in isolation."),
    ("A query becomes faster after caching, but the production workload is mostly first-time reads. What is the limitation?", "The warm-cache result may not represent production's cold-read pattern", ["Cache makes outputs nondeterministic by definition", "The query cannot use a profile", "The warm result proves a layout change"], "Cache state must match the workload being evaluated."),
    ("A layout/index takes 0.3 seconds to build and saves 0.1 seconds per repeated query. When does it break even approximately?", "After about three saved queries, ignoring other maintenance costs", ["Before the first query", "Never, because indexes cannot amortize", "Only after 30,000 queries"], "Three 0.1-second savings offset a 0.3-second build cost before ongoing costs."),
    ("A team reports a 25% speedup from one run before and one after. What is the main evidence gap?", "Run-to-run variability and comparable repeated trials are unknown", ["The query must have more comments", "The table needs a new name", "A speedup cannot be measured"], "Repeated runs and a robust summary help distinguish signal from noise."),
    ("Adaptive execution changes the planned join at runtime. Which plan should be used to explain observed behavior?", "The executed plan/profile together with relevant runtime metrics", ["Only the original logical SQL", "Only the initial estimate", "A plan from a different input snapshot"], "Runtime adaptations mean the executed plan may differ from the initial plan."),
    ("A new clustering layout reduces scanned bytes but increases write amplification. What should be reported?", "Read benefit and write/maintenance cost together", ["Only the reduced scan", "Only the table size", "A guaranteed net cost reduction"], "A layout trade-off spans read and write workloads."),
    ("A skewed join has one key with 35% of rows. Which profile evidence supports investigating skew?", "Per-task or partition imbalance and straggler duration", ["The query's alias names", "The billing table's row order", "The number of source columns"], "Skew creates uneven work; task/partition imbalance is relevant evidence."),
    ("A larger warehouse reduces runtime but doubles observed usage. Which conclusion is valid?", "Report latency and usage trade-off against the workload objective", ["The faster run is always cheaper", "Usage should be omitted", "The result is invalid because compute changed"], "Compute sizing trades off response time and resource usage; the target objective decides."),
    ("A broadcast hint makes a query slower on the full data set. What should happen next?", "Retain the baseline and inspect actual size/profile before revising the hypothesis", ["Increase the hint strength", "Claim success from the small sample", "Ignore result-equivalence checks"], "Evidence contradicted the hypothesis; investigate before making another controlled change."),
    ("A benchmark selects the fastest of 20 runs and omits the rest. What is the bias?", "Best-case selection hides typical variability and performance", ["The sample is too large", "The profile is over-detailed", "The input checksum is unnecessary"], "Cherry-picking the fastest trial exaggerates typical performance."),
    ("A SQL rewrite removes a LEFT JOIN that supplies no selected columns. What must be verified?", "That join multiplicity and row-preservation semantics do not change", ["That the query has the same whitespace", "That the table has a new owner", "That the warehouse is stopped"], "Even unused columns can affect row multiplicity and outer-join behavior."),
    ("A predicate filters on `event_date`, but files are organized by unrelated customer ranges. What is the likely result?", "The layout may not prune many files for that predicate", ["All files are guaranteed to be skipped", "The query is automatically cached", "The result becomes an approximate count"], "Physical organization and collected statistics must align with common predicates."),
    ("A profile shows an aggregate dominates after a join is improved. What is the next experiment?", "Form a new single-variable hypothesis for the aggregate stage", ["Keep changing join hints", "Change input and compute together", "Declare the query fully optimized"], "Once the bottleneck shifts, investigate the new critical stage with a separate controlled change."),
    ("A query is faster only because the new test scans a smaller snapshot. How should the result be classified?", "Not comparable; rerun on the same input version", ["A valid optimization", "A cost reduction", "A warm-cache win"], "Input differences confound the performance comparison."),
    ("A one-million-row local Python benchmark shows an indexed lookup win. What does it prove about Databricks?", "Only the local fixture's behavior; managed Spark/Delta performance remains untested", ["It proves Databricks will be faster", "It proves cluster sizing is optimal", "It proves billing cost is lower"], "A local algorithm experiment is not evidence of managed runtime performance."),
    ("A statistics update is proposed, but the query filters on a different column than the collected statistics. What should be expected?", "The proposed change may not improve pruning for that predicate", ["All queries will improve equally", "The result checksum changes", "Statistics remove the need for profiling"], "Statistics help only where they support the relevant predicates and engine decisions."),
    ("A candidate optimization lowers median time 12% but increases p95 latency 40%. What should the review include?", "Both distribution changes and the workload's latency objective", ["Only the median", "Only the fastest run", "A claim of universal improvement"], "Tail latency can matter even when the median improves."),
    ("A query profile says most time is in result transfer after execution. What is a sensible next step?", "Check result volume and client consumption before tuning the scan plan", ["Rewrite the join immediately", "Change table clustering", "Increase statistics collection"], "The measured slow stage is after execution; result size/client transfer should be investigated."),
    ("A dynamic filter is selective in one day but not another. What should the benchmark represent?", "Representative predicate selectivity and data distribution across workload periods", ["Only the smallest day", "A random row count without predicates", "The query text alone"], "Performance conclusions should reflect realistic selectivity and distribution variation."),
    ("A cached query is repeatedly fast but the cache invalidates after each daily write. Which limitation matters?", "The warm-cache benefit may not persist across the actual refresh cycle", ["The query cannot be correct", "The table must be partitioned by user", "A billing unit converts to bytes"], "Cache lifetime and write patterns determine whether the measured benefit is operationally relevant."),
    ("A large partitioned table has thousands of tiny partitions and a selective query. What should be investigated?", "Partition/file overhead and whether partitioning matches access patterns", ["Whether to add more tiny partitions", "The SQL capitalization", "The user's display name"], "Excessive small partitions can add overhead; layout should be measured against workload access."),
    ("A join test has identical output rows but different duplicate multiplicity. Which check detects the issue?", "Compare key multiplicities or grouped counts, not only distinct keys", ["Compare only distinct key sets", "Compare the table comment", "Compare the number of query stages"], "Distinct keys can match while duplicate counts change."),
    ("A cluster setting change improves one test but increases startup delay for short jobs. What should be compared?", "End-to-end objective including startup, execution, concurrency, and usage", ["Execution time only", "The fastest long-running query", "The cluster display name"], "Short jobs may be dominated by startup; compare the full workload objective."),
    ("The team cannot access billing usage during an optimization trial. How should cost be reported?", "State the measured performance and mark usage/cost unobservable", ["Estimate exact dollars from elapsed time", "Report zero cost", "Copy the old cost value"], "No billing access means cost is not measured; performance can still be reported with that limitation."),
    ("A hypothesis says a broadcast will reduce shuffle. Which observed metric most directly tests it?", "Shuffle bytes/records or exchange work in the executed profile", ["Number of comments in SQL", "Table owner", "Dashboard refresh color"], "The expected mechanism is less shuffle, so inspect shuffle/exchange evidence."),
    ("A team changes a join strategy and result checksum matches, but permissions differ between runs. Is the comparison complete?", "No; identity and access conditions must also be comparable", ["Yes; checksum alone is sufficient", "Yes; permissions do not affect query plans", "No; all queries must use a different identity"], "Identity/permissions are part of controlled conditions and can affect result visibility or execution."),
    ("A data-skipping change helps one selective query but increases maintenance time beyond the SLA window. What is the decision criterion?", "Net workload benefit under both query and maintenance objectives", ["Keep it because the query is faster", "Ignore maintenance because it is offline", "Report only scanned bytes"], "Maintenance competes for resources and must be included in the workload-level decision."),
    ("A single query is already below its latency objective; another optimization has no measurable effect and adds complexity. What is the sound choice?", "Stop and retain the simpler design unless a measured need appears", ["Keep tuning indefinitely", "Claim a speedup from noise", "Increase compute by default"], "Stop when objectives are met and added complexity has no evidence-backed benefit."),
    ("A selective query touches thousands of tiny files. Which issue should be investigated?", "File/partition overhead and whether compaction fits the workload", ["SQL keyword capitalization", "The user's display name", "The number of dashboard colors"], "Many tiny files can add planning and read overhead; measure the effect before changing layout."),
    ("A query profile shows result transfer dominates after operators finish. What is the best next investigation?", "Result volume and client consumption path", ["Broadcast the largest table", "Rewrite the scan predicate first", "Change table ownership"], "The observed slow phase is result transfer, so inspect result size and client behavior first."),
    ("The team proposes refreshing statistics, but the slow query filters on an unrelated column. What should they verify?", "That the statistics support the actual predicate or planning decision", ["That the table has a descriptive comment", "That the SQL is lowercase", "That the dashboard refreshes hourly"], "Statistics are useful only when they inform the relevant optimizer decision."),
    ("A query profile shows uneven partition work and one long-running task. Which evidence-based hypothesis is strongest?", "A skewed key or partition may be creating a straggler", ["The query has too few comments", "The billing unit is incorrect", "The result checksum is too long"], "Partition imbalance plus a straggler supports investigating skew and key distribution."),
    ("A new layout improves one selective report but increases rewrite duration and competes with ingestion. Which comparison is needed?", "Read benefit, maintenance cost, concurrency, and agreed workload objectives", ["Only the report's fastest run", "Only total table size", "The new layout's name"], "Layout changes affect both query and maintenance workloads."),
    ("A query meets p50 latency but misses its p95 objective. Which result should guide the next change?", "Tail-latency evidence and the SLA's percentile objective", ["Only the median", "The fastest of all trials", "A list-price cost without time range"], "The workload objective is p95, so median alone cannot establish success."),
    ("A join rewrite changes NULL handling but keeps the same non-NULL rows. How should it be treated?", "A semantic change requiring correctness review, not a pure performance comparison", ["An automatic pass if it's faster", "A cache improvement", "A storage-layout change"], "NULL semantics are part of query correctness and must remain equivalent for an optimization claim."),
    ("A compute increase improves one long query but worsens concurrent dashboard queueing. What should the next experiment include?", "The concurrent workload and end-to-end latency distribution", ["Only the long query's operator time", "A single warm run", "The cluster display label"], "Sizing decisions should reflect concurrency and user-facing latency, not one isolated query."),
    ("A selective index-like layout helps repeated queries but is rebuilt after every batch. Which cost is missing from a read-only benchmark?", "Build and ongoing maintenance cost", ["The SQL text hash", "The query's output schema", "The user's group membership"], "Repeated setup and maintenance can outweigh per-query savings."),
    ("A tuning change lowers scanned bytes but violates the workload's freshness window due to longer maintenance. What is the correct decision?", "Reject or revise it against the combined freshness and query objectives", ["Accept because bytes scanned fell", "Ignore the maintenance run", "Report the query as universally optimized"], "A local query improvement cannot override a missed end-to-end workload objective."),
    ("A proposed follow-up has no reproducible gain and adds a new maintenance dependency. Which stop conditions apply? Select all that apply.", ["Repeated comparable trials show no measurable improvement", "Added operational complexity is unsupported by workload benefit"], ["One noisy run is faster", "The proposal uses fewer SQL lines"], "A team should stop when repeated evidence shows no gain and added complexity lacks a supported benefit."),
]

# Rewrite these deliberately authored scenarios as multi-select rather than
# generating multi-answer questions by changing only the type label.
MONITORING[11] = (
    "Which evidence should be retained to connect a task attempt to query-profile evidence? Select all that apply.",
    ["Job run and task-attempt identifiers", "Statement ID and workspace"],
    ["Dashboard color", "Catalog owner name"],
    "Run/task IDs locate the attempt; statement ID and workspace identify the query execution and its profile.",
)
MONITORING[16] = (
    "Which items belong in a reproducible incident timeline? Select all that apply.",
    ["Alert time and the metric window", "Run/task attempt and statement ID"],
    ["An unverified root-cause claim", "A screenshot without input version"],
    "A timeline needs ordered event times and execution identifiers; hypotheses must remain labeled as hypotheses.",
)
MONITORING[23] = (
    "Which fields make a usage summary auditable before estimating dollars? Select all that apply.",
    ["Usage quantity and unit", "Bounded interval, product/SKU, and attribution", "Effective-price assumptions and access limits"],
    ["Dashboard color and row order"],
    "Units, interval, resource attribution, and price assumptions are needed to interpret usage and any estimate.",
)
MONITORING[29] = (
    "A multi-workspace usage report combines different billing products. Which safeguards are required? Select all that apply.",
    ["Keep quantities grouped by unit", "Bound the interval and preserve workspace/product attribution"],
    ["Rename every unit to DBU", "Average quantities before grouping"],
    "Different units cannot be added without a valid conversion; retaining interval and attribution preserves scope.",
)
MONITORING[35] = (
    "A legal hold applies to one audit row while the rest of an erasure request is processed. Which statements are correct? Select all that apply.",
    ["Document the held exception, owner, purpose, and review condition", "Report completed and retained scope separately"],
    ["Claim all data was physically purged", "Delete evidence of the exception"],
    "A scoped status shows completed work while preserving an explicit, reviewable retention exception.",
)
MONITORING[40] = (
    "A cost report cannot read billing system tables but can read job-run metadata. Which actions are defensible? Select all that apply.",
    ["Report job activity with its source", "Mark usage and cost unavailable to this identity"],
    ["Infer exact dollars from duration", "Report zero cost"],
    "Run metadata can show activity but does not establish billable usage or cost.",
)
MONITORING[43] = (
    "An incident timeline combines source logs and job events from different systems. What should be recorded? Select all that apply.",
    ["Timezone and clock-source assumptions", "Normalized event timestamps"],
    ["String sort order only", "An assumption that every system uses local time"],
    "Time-zone and clock differences can change event order, so record the source and normalize before analysis.",
)
MONITORING[47] = (
    "A count reconciliation is short by 12 rows and quarantine contains 12 rows. What else is needed to pass? Select all that apply.",
    ["Verify the exact 12 source keys appear in quarantine", "Check each quarantined row has a reason"],
    ["Accept totals without examining keys", "Move all quarantine rows into the target"],
    "Matching totals alone does not prove record identity or explain why those rows were rejected.",
)

OPTIMIZATION[6] = (
    "Before broadcasting a filtered dimension, which evidence should be checked? Select all that apply.",
    ["Actual build-side size after filtering", "Memory headroom and key multiplicity"],
    ["Unfiltered catalog size only", "SQL capitalization"],
    "Broadcast suitability depends on the actual build side, memory, and join cardinality.",
)
OPTIMIZATION[13] = (
    "Which checks should gate acceptance of a faster rewritten join? Select all that apply.",
    ["Compare key set and value checksum", "Compare duplicate multiplicity and access behavior"],
    ["Compare query text length", "Compare only the fastest runtime"],
    "Correctness includes values, keys, multiplicity, and access; a fast but changed result fails.",
)
OPTIMIZATION[20] = (
    "A join has one key with 35% of input rows. Which evidence supports a skew diagnosis? Select all that apply.",
    ["Task/partition work is uneven", "A small number of stragglers dominate stage completion"],
    ["The SQL alias names", "The table comment"],
    "Skew is supported by uneven task or partition work and straggler behavior, not naming details.",
)
OPTIMIZATION[27] = (
    "After a join improvement, aggregation becomes the dominant stage. What should the next experiment do? Select all that apply.",
    ["Form a new hypothesis for the aggregate stage", "Keep input and semantics fixed while testing one factor"],
    ["Continue changing the old join hint", "Change input and compute together"],
    "A shifted bottleneck calls for a separate, controlled hypothesis about the new critical stage.",
)
OPTIMIZATION[33] = (
    "A predicate's selectivity varies greatly by season. What should a representative benchmark include? Select all that apply.",
    ["Representative data distributions", "The actual predicate and multiple workload periods"],
    ["Only the smallest day", "A random row count without filter predicates"],
    "A performance result should reflect realistic data and selectivity variation for the workload.",
)
OPTIMIZATION[39] = (
    "A hypothesis predicts a broadcast will reduce shuffle. Which observations test that mechanism? Select all that apply.",
    ["Shuffle bytes or records", "Executed join strategy and exchange operators"],
    ["SQL comment count", "Dashboard color"],
    "Inspect the expected mechanism in the executed profile, not unrelated presentation details.",
)
OPTIMIZATION[45] = (
    "A layout change improves a read query but adds maintenance work. What belongs in the decision? Select all that apply.",
    ["Read benefit and write/maintenance cost", "Other workload impact and the agreed objective"],
    ["Only the best read runtime", "Table size alone"],
    "Layout changes affect a workload portfolio and maintenance demand, not just one query's scan time.",
)
OPTIMIZATION[52] = (
    "When should a team stop tuning a query that already meets its objective? Select all that apply.",
    ["Further changes show no measurable benefit", "Added complexity or cost exceeds the supported benefit"],
    ["A noisy single run looks faster", "The query has fewer lines"],
    "Stop when evidence no longer supports additional complexity or cost; avoid claims based on noise.",
)
MONITORING[17] = (
    "A contract defines duplicate rate as duplicate records divided by raw records. What is the rate for 30 duplicates in 1,200 raw rows?",
    "2.5%",
    ["30%", "97.5%", "0.25%"],
    "30 / 1,200 = 0.025, or 2.5%; use the denominator specified by the metric contract.",
)
MONITORING[37] = (
    "Expected and actual target both contain 100 keys, but three keys have different values. Which reconciliation check finds the defect?",
    "Compare values or versions by key, not just key count",
    ["Compare only total rows", "Compare table storage size", "Compare job duration"],
    "Counts and key sets can match while values are stale or incorrect; compare the expected per-key state.",
)
MONITORING[43] = (
    "A job succeeds at 05:55 UTC, but the latest source event is from 03:30 UTC and the freshness objective is 05:45. Which statements should the monitor report? Select all that apply.",
    ["Job execution succeeded", "The freshness objective failed"],
    ["All objectives passed because the job is green", "Freshness is zero"],
    "Execution status and data freshness measure different conditions; the latest usable data misses the objective.",
)
MONITORING[44] = (
    "A p99 latency alert repeatedly fires and clears as measurements hover around its threshold. Which change reduces alert flapping while preserving breach visibility?",
    "Use a defined evaluation window or hysteresis and retain a separate signal for sustained breaches",
    ["Raise the threshold until alerts stop", "Discard every second measurement", "Disable the alert during busy periods"],
    "A documented window or hysteresis stabilizes noisy boundaries; it must not conceal a sustained objective failure.",
)
OPTIMIZATION[19] = (
    "A table is reclustered before hourly MERGE updates. Which trade-off should be measured?",
    "Read-scan savings against bytes/files rewritten by frequent updates",
    ["Only the SQL text length", "Only the number of dashboard users", "The catalog description"],
    "A layout may reduce reads while increasing rewrite work under a high-churn update pattern.",
)
OPTIMIZATION[37] = (
    "A pipeline doubles throughput after a tuning change and uses 1.5 times the DBU quantity. Which normalized measure best assesses compute efficiency?",
    "DBU quantity per million processed rows, alongside total usage and latency",
    ["Total DBU quantity alone", "Elapsed time divided by number of SQL lines", "The fastest single-run latency only"],
    "Normalizing usage by work processed reveals efficiency while total usage and latency retain operational context.",
)
OPTIMIZATION[39] = (
    "A broadcast hint appears in SQL, but the executed plan shows a shuffle join. Which checks are useful? Select all that apply.",
    ["Inspect the executed plan/profile rather than infer from the hint text", "Check hint eligibility, build-side size, and optimizer/runtime decisions"],
    ["Assume the hint was honored", "Compare only the SQL comment"],
    "A hint does not prove the runtime used that strategy; inspect the executed plan and relevant eligibility evidence.",
)
OPTIMIZATION[43] = (
    "A query profile shows a Python UDF dominates execution. What should be measured before replacing it?",
    "Rows entering the UDF, serialization/compute time, and equivalent output behavior",
    ["The table owner's name", "SQL capitalization", "Dashboard color"],
    "Measure the UDF stage and preserve output semantics before selecting an alternative implementation.",
)
OPTIMIZATION[45] = (
    "A join's estimated build side is 40 MB but its actual size is 1.2 GB. Which follow-up checks are most relevant? Select all that apply.",
    ["Statistics freshness on filtered/join columns", "Actual versus estimated cardinality after filters and joins"],
    ["The query's line count", "Whether the table has an emoji in its name"],
    "A large estimate error can cause a poor join choice; inspect statistics and actual cardinality at the relevant stage.",
)
MONITORING[24] = (
    "A query profile shows 50,000 rows at a scan operator and 49,500 rows returned. Does the 500-row difference alone prove data loss?",
    "No; operator row counts are stage metrics, so reconcile business keys/source and target separately",
    ["Yes; every scan row must be returned", "No; query profiles cannot show row counts", "Yes; the missing rows must be duplicates"],
    "Intermediate operators can filter, join, or aggregate; business reconciliation requires its own source/target oracle.",
)
MONITORING[36] = (
    "A freshness monitor receives no samples for two hours, but its dashboard keeps the last green value. How should the monitor classify this interval?",
    "Telemetry is missing or stale; do not report the last value as a current healthy measurement",
    ["Freshness is zero", "The last green value proves the source is current", "Treat the missing samples as successful evaluations"],
    "A retained display value is not a new measurement; surface missing telemetry separately from a healthy objective result.",
)
MONITORING[40] = (
    "An account-level usage total fell after a workspace migration. Which coverage checks are useful? Select all that apply.",
    ["Include the account's relevant workspace IDs", "Check product, date interval, region coverage, and record delivery"],
    ["Assume the table contains only the current workspace", "Drop rows from the old workspace without reconciling them"],
    "An account report needs complete workspace and product/time coverage; migration can change identifiers or delivery scope.",
)
OPTIMIZATION[34] = (
    "A table has millions of sparse partitions by `user_id`, while most queries filter by date. What should be investigated?",
    "Whether high-cardinality partitions add overhead without pruning the common date workload",
    ["Whether to add even more user partitions", "The SQL capitalization", "The dashboard theme"],
    "Partition strategy should match common access patterns; sparse high-cardinality partitions can add overhead.",
)
MONITORING[2] = (
    "A freshness SLO is 99.5% over a 30-day period. If measured minute-by-minute, how much violation time fits the error budget?",
    "216 minutes",
    ["21.6 minutes", "720 minutes", "2,160 minutes"],
    "Thirty days contain 43,200 minutes; 0.5% of that is 216 minutes. State the SLO window and measurement unit.",
)
MONITORING[35] = (
    "An alert grouped by `device_id` creates thousands of pages for one regional incident. Which changes reduce alert cardinality safely? Select all that apply.",
    ["Page on a stable service/region incident key", "Keep per-device drill-down in a dashboard or sampled diagnostic"],
    ["Generate one new alert key per device per evaluation", "Suppress all alerts until the next monthly report"],
    "Aggregate paging at an actionable service boundary while retaining drill-down evidence; avoid per-evaluation notification floods.",
)
OPTIMIZATION[43] = (
    "An executed plan scans the same filtered dimension twice because two consumers reuse a CTE. What should be tested?",
    "Verify whether the engine reuses the scan; test a reuse/materialization strategy only if it preserves output and reduces measured work",
    ["Assume a CTE is always materialized", "Change the input snapshot and compare runtimes", "Add a broadcast hint without checking the plan"],
    "SQL syntax does not guarantee physical reuse; inspect the executed plan and measure any candidate while preserving semantics.",
)

MULTI_MONITORING = {12, 17, 24, 30, 36, 41, 44, 48}
MULTI_OPTIMIZATION = {7, 14, 21, 28, 34, 40, 46, 53}


def build(domain: str, rows: list, multi_indexes: set[int], path: Path, easy: int, medium: int):
    output = []
    singles = 0
    for i, (stem, correct, distractors, explanation) in enumerate(rows, 1):
        correct_count = len(correct) if isinstance(correct, (tuple, list)) else 1
        assert len(distractors) == (4 - correct_count if i in multi_indexes else 3), (domain, i)
        difficulty = 1 if i <= easy else (2 if i <= easy + medium else 3)
        if i in multi_indexes:
            correct = list(correct) if isinstance(correct, (tuple, list)) else [correct]
            assert 2 <= len(correct) <= 3
            slots = ([(0, 1, 2), (1, 2, 3), (0, 2, 3), (0, 1, 3)][(i // 4) % 4]
                     if len(correct) == 3 else [(0, 2), (1, 3), (0, 3), (1, 2)][(i // 4) % 4])
            options = [None] * 4
            for slot, value in zip(slots, correct):
                options[slot] = value
            for slot, value in zip([n for n in range(4) if n not in slots], distractors):
                options[slot] = value
            answer = list(slots)
            question_type = 'multi'
        else:
            slot = singles % 4
            singles += 1
            options = list(distractors)
            options.insert(slot, correct)
            answer = slot
            question_type = 'single'
        output.append({'type': question_type, 'domain': domain, 'difficulty': difficulty,
                       'stem': stem, 'options': options, 'answer': answer, 'explanation': explanation})
    path.write_text(yaml.safe_dump({'domain': domain, 'questions': output}, allow_unicode=True,
                                  sort_keys=False, width=110), encoding='utf-8')
    return output


def main():
    monitoring = build('monitoring', MONITORING, MULTI_MONITORING,
                       ROOT / 'questions/monitoring-b5.yaml', easy=5, medium=23)
    optimization = build('optimization', OPTIMIZATION, MULTI_OPTIMIZATION,
                         ROOT / 'questions/optimization-b5.yaml', easy=5, medium=26)
    print({'monitoring': len(monitoring), 'optimization': len(optimization),
           'total': len(monitoring) + len(optimization)})


if __name__ == '__main__':
    main()
