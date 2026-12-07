"""Aggregate real learner AI usage from a private Wrangler D1 SQL export.

The script emits counts and latency only. It never prints chat text, IDs, reasons,
API keys, or individual learner records. Keep the input export outside the repo.
"""
import argparse
import json
import math
import sqlite3
import statistics
from pathlib import Path


def scalar(db, sql):
    return db.execute(sql).fetchone()[0]


def latency(rows):
    successful = sorted(ms for ok, ms in rows if ok)
    return {
        'logged_provider_attempts': len(rows),
        'successful_attempts': len(successful),
        'failed_attempts': len(rows) - len(successful),
        'success_median_ms': statistics.median(successful) if successful else None,
        'success_p90_ms': successful[math.ceil(len(successful) * 0.9) - 1] if successful else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_d1_export', type=Path)
    args = parser.parse_args()
    db = sqlite3.connect(':memory:')
    db.executescript(args.private_d1_export.read_text(encoding='utf-8'))
    result = {
        'chat_threads': scalar(db, 'SELECT COUNT(*) FROM chat_threads'),
        'learner_messages': scalar(db, "SELECT COUNT(*) FROM chat_messages WHERE role='user'"),
        'assistant_messages': scalar(db, "SELECT COUNT(*) FROM chat_messages WHERE role='assistant'"),
        'ai_eng_learner_messages': scalar(db, "SELECT COUNT(*) FROM chat_messages m JOIN chat_threads t ON t.id=m.thread_id WHERE t.track_id='ai-eng' AND m.role='user'"),
        'feedback_up': scalar(db, "SELECT COUNT(*) FROM chat_feedback WHERE rating='up'"),
        'feedback_down': scalar(db, "SELECT COUNT(*) FROM chat_feedback WHERE rating='down'"),
        'ai_graded_exam_answers': scalar(db, "SELECT COUNT(*) FROM exam_answers WHERE feedback LIKE 'AI chấm:%'"),
        'provider_attempts': {},
    }
    for task in ('chat', 'chat-lesson', 'explain', 'judge'):
        rows = db.execute('SELECT ok, ms FROM ai_log WHERE task=?', (task,)).fetchall()
        result['provider_attempts'][task] = latency(rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
