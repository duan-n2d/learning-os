"""Audit source resources, guide links, deck/domain references and direct HTTP access."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
from collections import Counter
import hashlib
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]


def fetch(url):
    try:
        with urlopen(Request(url, headers={'User-Agent': 'learning-os-content-review'}), timeout=40) as response:
            body = response.read()
            return dict(url=url, status=response.status, final_url=response.url, bytes=len(body),
                        body_sha256=hashlib.sha256(body).hexdigest())
    except HTTPError as exc:
        return dict(url=url, status=exc.code, error=str(exc))
    except URLError as exc:
        return dict(url=url, status=None, error=str(exc.reason))


def main():
    path_file = ROOT / 'path.yaml'
    doc = yaml.safe_load(path_file.read_text(encoding='utf-8'))
    track = yaml.safe_load((ROOT / 'track.yaml').read_text(encoding='utf-8'))
    known_domains = {d['id'] for d in track['exam']['domains']}
    decks = {yaml.safe_load(p.read_text(encoding='utf-8'))['id'] for p in (ROOT / 'decks').glob('*.yaml')}
    libraries = {p.stem for p in (ROOT / 'library').glob('*.md')}
    learns = {track['id'] + '/' + yaml.safe_load(p.read_text(encoding='utf-8'))['id']
              for p in (ROOT / 'learn').glob('*.yaml')}
    rows, unresolved, external, internal = [], [], set(), []
    for chapter in doc['chapters']:
        for lesson in chapter['lessons']:
            guide = lesson.get('guide', '')
            links = re.findall(r'/learn/([^\s)]+?)(?:[).,]|\s|$)', guide)
            item = dict(chapter=chapter['id'], id=lesson['id'], minutes=lesson.get('minutes', 25),
                        deck=lesson.get('deck'), domain=lesson.get('domain'), guide_learn_links=links,
                        internal_library_resources=0, resources=lesson.get('resources', []))
            if item['deck'] not in decks:
                unresolved.append(dict(lesson=lesson['id'], type='deck', target=item['deck']))
            if item['domain'] not in known_domains:
                unresolved.append(dict(lesson=lesson['id'], type='domain', target=item['domain']))
            for link in links:
                if link not in learns:
                    unresolved.append(dict(lesson=lesson['id'], type='learn', target=link))
            for resource in lesson.get('resources', []):
                url = resource['url']
                if url.startswith('https://'):
                    external.add(url)
                elif url.startswith('/library/' + track['id'] + '/'):
                    if url.rsplit('/', 1)[-1] not in libraries:
                        unresolved.append(dict(lesson=lesson['id'], type='library', target=url))
                    internal.append(dict(lesson=lesson['id'], url=url))
                    item['internal_library_resources'] += 1
                else:
                    unresolved.append(dict(lesson=lesson['id'], type='resource', target=url))
            rows.append(item)
    with ThreadPoolExecutor(max_workers=4) as pool:
        fetched = list(pool.map(fetch, sorted(external)))
    report = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(), path_sha256=hashlib.sha256(path_file.read_bytes()).hexdigest(),
                  scope='Reference/link inventory and HTTP reachability, not semantic or cloud runtime acceptance',
                  lesson_count=len(rows), chapters=len(doc['chapters']), study_minutes=sum(r['minutes'] for r in rows),
                  deck_counts=dict(Counter(r['deck'] for r in rows)), domain_counts=dict(Counter(r['domain'] for r in rows)),
                  missing_path_domains=sorted(known_domains - {r['domain'] for r in rows}),
                  existing_learn_count=len(learns), guide_learn_link_count=sum(len(r['guide_learn_links']) for r in rows),
                  checkpoint_ids=[r['id'] for r in rows if r['id'].endswith('-checkpoint')],
                  internal_resource_count=len(internal), internal_resources=internal,
                  lessons_without_library_resource=[r['id'] for r in rows if not r['internal_library_resources']],
                  external_unique=len(external), external_rows=fetched, rows=rows, unresolved=unresolved,
                  source_edits=0, ids_changed=0, seeded=False, deployed=False, full_track_complete=False)
    report['passed'] = not unresolved and all(r['status'] == 200 for r in fetched)
    (ROOT / 'practice/runtime-evidence/path-link-audit.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ['passed', 'lesson_count', 'study_minutes', 'external_unique',
                      'internal_resource_count', 'guide_learn_link_count', 'missing_path_domains']}))
    assert report['passed']


if __name__ == '__main__':
    main()
