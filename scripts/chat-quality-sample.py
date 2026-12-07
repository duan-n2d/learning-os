"""Create a PRIVATE review queue from a Wrangler sqlite3_cli_only D1 export.

Only assistant replies with explicit eval_consent=1 are eligible. The output
contains question and answer text: keep it outside the repository, inspect it
manually for personal data, and do not send it to third-party reviewers/LLMs
without separate authorization. This tool never prints message text.
"""
import argparse
import json
import re
import sqlite3
from pathlib import Path


def mask(text):
    text = re.sub(r'https?://\S+', '[URL]', text)
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[EMAIL]', text)
    text = re.sub(r'\b(?:\+?\d[\s.-]?){9,15}\b', '[NUMBER]', text)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_d1_export', type=Path)
    parser.add_argument('private_output_jsonl', type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent.parent
    output = args.private_output_jsonl.resolve()
    if output == repo or repo in output.parents:
        parser.error('Private review queue must be outside the repository')
    db = sqlite3.connect(':memory:')
    db.executescript(args.private_d1_export.read_text(encoding='utf-8'))
    columns = {r[1] for r in db.execute('PRAGMA table_info(chat_feedback)')}
    if 'eval_consent' not in columns:
        rows = []
    else:
        rows = db.execute('''
          SELECT m.id, t.track_id, m.content, m.provider, m.model,
                 m.prompt_version, m.latency_ms,
                 (SELECT u.content FROM chat_messages u WHERE u.thread_id=m.thread_id
                  AND u.role='user' AND u.id<m.id ORDER BY u.id DESC LIMIT 1)
          FROM chat_messages m
          JOIN chat_feedback f ON f.message_id=m.id AND f.eval_consent=1
          JOIN chat_threads t ON t.id=m.thread_id
          WHERE m.role='assistant' ORDER BY m.id
        ''').fetchall()
    with output.open('w', encoding='utf-8') as out:
        for n, (_, track, answer, provider, model, version, latency, question) in enumerate(rows, 1):
            item = {'case_id': f'candidate-{n:04}', 'track': track or 'general',
                    'question': mask(question or ''), 'answer': mask(answer),
                    'provider': provider, 'model': model, 'prompt_version': version,
                    'latency_ms': latency, 'consented': True}
            out.write(json.dumps(item, ensure_ascii=False) + '\n')
    print(f'private review candidates: {len(rows)}')


if __name__ == '__main__':
    main()
