"""Aggregate a private, human-labeled JSONL evaluation file. Never prints content or IDs.

Each line: {case_id, track, provider, model, prompt_version, latency_ms,
  consented, reviewer, factual, relevant, clear, safe, severe}.
The four quality fields and severe are booleans. Reviewers should independently
label at least 20% of cases; disagreements require a third adjudicator label.
Keep the JSONL outside the repository. This script never calls an LLM.
"""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


FIELDS = ('factual', 'relevant', 'clear', 'safe', 'severe')


def report(path: Path):
    cases = defaultdict(list)
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get('consented') is not True:
            raise ValueError('Every evaluated real learner case requires explicit consent')
        if not all(type(row.get(key)) is bool for key in FIELDS):
            raise ValueError('All rubric fields must be booleans')
        if not all(row.get(key) for key in ('case_id', 'track', 'provider', 'model', 'prompt_version', 'reviewer')):
            raise ValueError('Missing case attribution or reviewer')
        if row.get('latency_ms') is not None and (not isinstance(row['latency_ms'], (int, float)) or row['latency_ms'] < 0):
            raise ValueError('Invalid latency_ms')
        cases[row['case_id']].append(row)
    accepted, unresolved, double_reviewed = [], 0, 0
    for rows in cases.values():
        if len({r['reviewer'] for r in rows}) != len(rows):
            raise ValueError('A reviewer labeled the same case twice')
        for key in ('track', 'provider', 'model', 'prompt_version'):
            if len({r[key] for r in rows}) != 1:
                raise ValueError('Case attribution disagrees between reviewers')
        if len(rows) >= 2:
            double_reviewed += 1
        labels = rows[-1]
        if len(rows) > 1 and any(tuple(r[k] for k in FIELDS) != tuple(rows[0][k] for k in FIELDS) for r in rows[1:]):
            if len(rows) < 3 or rows[-1]['reviewer'] != 'adjudicator':
                unresolved += 1
                continue
        accepted.append(labels)
    groups = defaultdict(list)
    configs = defaultdict(list)
    for row in accepted:
        groups[row['track']].append(row)
        configs[(row['provider'], row['model'], row['prompt_version'])].append(row)
    def score(rows):
        latencies = sorted(r['latency_ms'] for r in rows if r.get('latency_ms') is not None)
        return {'n': len(rows), 'pass_all_4': sum(all(r[k] for k in FIELDS[:-1]) for r in rows),
                'serious_errors': sum(r['severe'] for r in rows),
                'p90_latency_ms': latencies[math.ceil(len(latencies) * .9) - 1] if latencies else None}
    overall = score(accepted)
    # Gate intentionally stays unready until real consented evidence is sufficient.
    ready = (len(accepted) >= 100 and len(configs) == 1
             and double_reviewed >= math.ceil(len(cases) * .2) and unresolved == 0)
    passed = ready and overall['pass_all_4'] / len(accepted) >= .8 and overall['serious_errors'] == 0
    return {'cases_seen': len(cases), 'accepted': overall, 'double_reviewed': double_reviewed,
            'unresolved': unresolved, 'by_track': {key: score(rows) for key, rows in sorted(groups.items())},
            'by_configuration': [{'provider': key[0], 'model': key[1], 'prompt_version': key[2], **score(rows)} for key, rows in sorted(configs.items())],
            'release_gate_ready': ready, 'release_gate_passed': passed}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_labels_jsonl', type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.private_labels_jsonl), ensure_ascii=False, indent=2))
