"""Local reference benchmark for B5 experiment methodology; not a Databricks runtime test."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import struct
import time

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'practice/runtime-evidence/b5-local-benchmark.json'
SEED = 20261207
DEVICES = 10_000
EVENTS_PER_DEVICE = 100
TARGET_DEVICE_IDS = set(range(16))


def generate():
    rng = random.Random(SEED)
    rows = []
    digest = hashlib.sha256()
    for event_id in range(DEVICES * EVENTS_PER_DEVICE):
        device_id = rng.randrange(100) if rng.random() < 0.8 else rng.randrange(100, DEVICES)
        region = device_id % 8
        amount_cents = rng.randrange(-50, 50_001)
        row = (event_id, device_id, region, amount_cents)
        rows.append(row)
        digest.update(struct.pack('>IIIi', *row))
    return rows, digest.hexdigest()


def aggregate(rows):
    totals = defaultdict(lambda: [0, 0])
    for _, device_id, _, amount_cents in rows:
        if device_id in TARGET_DEVICE_IDS:
            totals[device_id][0] += 1
            totals[device_id][1] += amount_cents
    return {key: value for key, value in sorted(totals.items())}


def main():
    start = time.perf_counter()
    rows, input_sha = generate()
    generation_seconds = time.perf_counter() - start
    assert len(rows) == DEVICES * EVENTS_PER_DEVICE == 1_000_000
    assert len({row[0] for row in rows}) == len(rows)

    baseline = []
    expected = None
    for _ in range(3):
        t0 = time.perf_counter()
        result = aggregate(rows)
        baseline.append(time.perf_counter() - t0)
        if expected is None:
            expected = result
        assert result == expected

    t0 = time.perf_counter()
    by_device = defaultdict(list)
    for row in rows:
        by_device[row[1]].append(row)
    index_build_seconds = time.perf_counter() - t0
    optimized = []
    optimized_result = None
    for _ in range(3):
        t0 = time.perf_counter()
        selected = [row for device_id in sorted(TARGET_DEVICE_IDS) for row in by_device[device_id]]
        result = aggregate(selected)
        optimized.append(time.perf_counter() - t0)
        if optimized_result is None:
            optimized_result = result
        assert result == expected

    report = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Deterministic local Python reference experiment for methodology only; no Spark, Delta, Databricks query profile, billing table, or managed compute was used.',
        'seed': SEED,
        'devices': DEVICES,
        'events_per_device_target': EVENTS_PER_DEVICE,
        'events_generated': len(rows),
        'target_devices': sorted(TARGET_DEVICE_IDS),
        'input_sha256': input_sha,
        'generation_seconds': round(generation_seconds, 4),
        'baseline_full_scan_seconds': [round(x, 4) for x in baseline],
        'indexed_build_seconds': round(index_build_seconds, 4),
        'indexed_select_and_aggregate_seconds': [round(x, 4) for x in optimized],
        'target_rows': sum(x[0] for x in expected.values()),
        'target_amount_cents': sum(x[1] for x in expected.values()),
        'result_equal_all_trials': True,
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'seeded': False,
        'deployed': False,
    }
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('events_generated', 'input_sha256', 'baseline_full_scan_seconds', 'indexed_build_seconds', 'indexed_select_and_aggregate_seconds', 'target_rows', 'result_equal_all_trials')}))


if __name__ == '__main__':
    main()
