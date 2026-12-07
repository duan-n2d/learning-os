"""Probe supplementary official grammar sources without changing lesson URLs."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import unescape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/2026-12-04-supplemental-grammar'
BASE = 'https://learnenglish.britishcouncil.org/free-resources/grammar/'
TARGETS = [
    ('b1-b2/conditionals-zero-first-second', 'Conditionals: zero, first and second'),
    ('b1-b2/conditionals-third-mixed', 'Conditionals: third and mixed'),
    ('english-grammar-reference/verbs-time-clauses-if-clauses', "Verbs in time clauses"),
    ('b1-b2/phrasal-verbs', 'Phrasal verbs'),
    ('c1/word-order-phrasal-verbs', 'Word order in phrasal verbs'),
    ('b1-b2/reported-speech-statements', 'Reported speech: statements'),
    ('b1-b2/reported-speech-questions', 'Reported speech: questions'),
    ('b1-b2/passives', 'Passives'),
]


def probe(target):
    path, marker = target
    url = BASE + path
    row = dict(url=url, checked_at_utc=datetime.now(timezone.utc).isoformat(),
               expected_title=marker, status=None, title=None, expected_title_present=False)
    try:
        with urlopen(Request(url, headers={'User-Agent': 'learning-os-source-audit/1.0'}), timeout=20) as response:
            data = response.read(3_000_000)
            text = data.decode('utf-8', errors='replace')
            title = re.search(r'<title[^>]*>(.*?)</title>', text, re.I | re.S)
            row.update(status=response.status, final_url=response.url,
                       title=unescape(title.group(1)).strip() if title else None,
                       response_sha256=hashlib.sha256(data).hexdigest())
            row['expected_title_present'] = bool(row['title'] and marker.casefold() in row['title'].casefold())
    except HTTPError as error:
        row.update(status=error.code, error=type(error).__name__)
    except (URLError, TimeoutError, OSError) as error:
        row['error'] = type(error).__name__ + ': ' + str(error)
    return row


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(probe, TARGETS))
    OUT.mkdir(parents=True, exist_ok=True)
    result = dict(scope='New supplemental URLs only; existing 30-URL audit is unchanged',
                  rows=rows, total=len(rows), http_200=sum(r['status'] == 200 for r in rows),
                  content_title_confirmed=sum(r['status'] == 200 and r['expected_title_present'] for r in rows),
                  helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  teaching_source_edits=0, original_cambridge_urls_confirmed=False)
    (OUT / 'direct-links.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
