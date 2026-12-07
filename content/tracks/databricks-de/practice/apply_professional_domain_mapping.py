"""Apply the user-selected Professional target and the reviewed 9-domain asset map."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import re
import shutil
import yaml


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'practice/runtime-evidence'
PROPOSAL = json.loads((EVIDENCE / 'professional-blueprint-2026-12-05/proposal.json').read_text(encoding='utf-8'))
BACKUP = EVIDENCE / '2026-12-06-professional-domain-mapping-before'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def patch_question_domains(raw: str, rows: list[dict]) -> tuple[int, str]:
    changes = 0
    positions = [m.start() for m in re.finditer(r'(?m)^  - type:', raw)]
    if len(positions) != len(rows):
        raise ValueError('Question block count differs from proposal map')
    for i, row in enumerate(sorted(rows, key=lambda r: r['number'])):
        start = positions[i]
        end = positions[i + 1] if i + 1 < len(positions) else len(raw)
        block = raw[start:end]
        match = re.search(r'(?m)^(    domain:\s*)([a-z0-9-]+)\s*$', block)
        if not match or match.group(2) != row['old_effective_domain']:
            raise ValueError(f'Old domain mismatch for question #{row["number"]}')
        # Validate the source question by position, including multiline literal stems.
        doc = yaml.safe_load(raw)
        if doc['questions'][i]['stem'] != row['stem']:
            raise ValueError(f'Question ordering/stem mismatch at #{row["number"]}')
        new_domain = row['proposed_domain']
        block = block[:match.start(2)] + new_domain + block[match.end(2):]
        raw = raw[:start] + block + raw[end:]
        changes += row['old_effective_domain'] != new_domain
        # Recompute subsequent block starts after replacing only an equal-length token is not safe.
        positions = [m.start() for m in re.finditer(r'(?m)^  - type:', raw)]
    return changes, raw


def patch_path_domains(raw: str, mappings: dict[str, str]) -> tuple[int, str]:
    changes = 0
    for slug, new_domain in mappings.items():
        marker = f'      - id: {slug}\n'
        if raw.count(marker) != 1:
            raise ValueError(f'Expected one path lesson {slug}')
        start = raw.index(marker)
        end = raw.find('\n      - id:', start + len(marker))
        if end < 0:
            end = len(raw)
        block = raw[start:end]
        match = re.search(r'(?m)^(        domain:\s*)([a-z0-9-]+)\s*$', block)
        if not match:
            raise ValueError(f'Missing path domain for {slug}')
        if match.group(2) != new_domain:
            block = block[:match.start(2)] + new_domain + block[match.end(2):]
            changes += 1
        raw = raw[:start] + block + raw[end:]
    # Refresh the old Associate-specific exam guide references while preserving path IDs.
    raw = re.sub(r'(?m)^          Mở trang chứng chỉ,.*$',
                 '          Đọc PDF exam guide Professional đang hiệu lực, ghi lại 9 domain và tỷ trọng; phân biệt 60 câu tính điểm với các câu có thể không tính điểm. Sau đó đọc kiến trúc lakehouse và ghi nguồn/ngày của thông tin.', raw, count=1)
    raw = raw.replace('title: Databricks Certified Data Engineer Associate',
                      'title: Databricks Certified Data Engineer Professional', 1)
    raw = raw.replace('url: https://www.databricks.com/learn/certification/data-engineer-associate',
                      'url: https://www.databricks.com/learn/certification/data-engineer-professional', 1)
    raw = raw.replace('url: /library/databricks-de/exam-overview-and-prep',
                      'url: /library/databricks-de/exam-overview-and-prep', 1)
    return changes, raw


def main() -> None:
    question_rows = PROPOSAL['questions']
    path_rows = [a for a in PROPOSAL['assets'] if a['kind'] == 'path']
    files = [ROOT / 'track.yaml', ROOT / 'path.yaml'] + [ROOT / 'questions' / f'{bank}.yaml'
              for bank in sorted({q['bank'] for q in question_rows})]
    BACKUP.mkdir(parents=True, exist_ok=True)
    for path in files:
        saved = BACKUP / path.name
        if not saved.exists():
            shutil.copy2(path, saved)
    before_hashes = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(BACKUP / p.name) for p in files}

    rows_by_bank: dict[str, list[dict]] = {}
    for row in question_rows:
        rows_by_bank.setdefault(row['bank'], []).append(row)
    q_changes = 0
    output_sources = {}
    for bank, rows in rows_by_bank.items():
        path = ROOT / 'questions' / f'{bank}.yaml'
        text = (BACKUP / path.name).read_text(encoding='utf-8')
        doc = yaml.safe_load(text)
        if len(rows) != len(doc['questions']):
            raise ValueError(f'Blueprint does not map every question in {bank}')
        if [r['stem'] for r in sorted(rows,key=lambda r:r['number'])] != [q['stem'] for q in doc['questions']]:
            raise ValueError(f'Blueprint question order/stems mismatch in {bank}')
        changes, text = patch_question_domains(text, rows)
        output_sources[path] = text
        q_changes += changes

    path_domains = {a['id']: a['proposed_domain'] for a in path_rows}
    path_file = ROOT / 'path.yaml'
    path_original = (BACKUP / path_file.name).read_text(encoding='utf-8')
    path_changes, path_text = patch_path_domains(path_original, path_domains)
    output_sources[path_file] = path_text

    track_file = ROOT / 'track.yaml'
    track = yaml.safe_load((BACKUP / track_file.name).read_text(encoding='utf-8'))
    track['name'] = 'Databricks Data Engineer Professional (đang chuyển đổi)'
    track['description'] = ('Lộ trình hướng tới Databricks Data Engineer Professional theo PDF exam guide hiệu lực 2026-10-09. '
                            'Nội dung hiện có đang được review và mở rộng; câu legacy chưa được tính là câu Professional đã nghiệm thu. '
                            'Mốc pass_pct 70 là ngưỡng nội bộ của ứng dụng, không phải điểm đậu chính thức; Databricks không công bố pass mark.')
    track['exam']['title'] = 'Luyện tập nội bộ — Databricks Data Engineer Professional'
    track['exam']['questions'] = 60
    track['exam']['minutes'] = 120
    track['exam']['domains'] = [
        {'id':'code-processing','name':'Code Processing','weight':23},
        {'id':'ingestion','name':'Data Ingestion','weight':12},
        {'id':'manipulation','name':'Data Manipulation','weight':12},
        {'id':'monitoring','name':'Monitoring and Alerting','weight':10},
        {'id':'optimization','name':'Cost and Performance','weight':15},
        {'id':'security-compliance','name':'Security and Compliance','weight':8},
        {'id':'governance','name':'Data Governance','weight':5},
        {'id':'debug-deploy','name':'Debugging and Deploying','weight':10},
        {'id':'data-modeling','name':'Data Modeling','weight':5},
    ]
    assert sum(d['weight'] for d in track['exam']['domains']) == 100
    output_sources[track_file] = yaml.safe_dump(track, allow_unicode=True, sort_keys=False, width=1000)

    for path, text in output_sources.items():
        path.write_text(text, encoding='utf-8')
    current_files = [track_file, path_file] + [ROOT / 'questions' / f'{bank}.yaml' for bank in sorted(rows_by_bank)]
    # Verify IDs (stem-derived) and all mapped domains through the normal parser.
    for bank, rows in rows_by_bank.items():
        doc = yaml.safe_load((ROOT / 'questions' / f'{bank}.yaml').read_text(encoding='utf-8'))
        assert all(q['domain'] == row['proposed_domain'] for q,row in zip(doc['questions'],sorted(rows,key=lambda r:r['number']),strict=True))
    parsed_path = yaml.safe_load(path_file.read_text(encoding='utf-8'))
    assert all(l['domain'] == path_domains[l['id']] for c in parsed_path['chapters'] for l in c['lessons'])
    receipt = {'checked_at_utc':datetime.now(timezone.utc).isoformat(),
               'scope':'Apply selected Professional target, official 9-domain weights, and proposed legacy question/path domain mappings; content acceptance remains false',
               'question_count_mapped':len(question_rows),'question_domain_fields_changed':q_changes,
               'path_lesson_count_mapped':len(path_rows),'path_domain_fields_changed':path_changes,
               'domains':track['exam']['domains'],'official_pass_mark_known':False,'internal_pass_pct':track['exam']['pass_pct'],
               'question_stems_changed':0,'question_ids_changed':0,'path_ids_changed':0,
               'professional_questions_accepted':0,'seeded':False,'deployed':False,
               'backup_dir':str(BACKUP.relative_to(ROOT)).replace('\\','/'),
               'source_sha256_before':before_hashes,
               'source_sha256_after':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in current_files}}
    (EVIDENCE/'professional-live-domain-mapping.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'passed':True,'questions_mapped':len(question_rows),'question_domain_changes':q_changes,
                      'path_lessons_mapped':len(path_rows),'path_domain_changes':path_changes,
                      'domains':len(track['exam']['domains']),'IDs_changed':0,'accepted_professional_questions':0},ensure_ascii=False))


if __name__ == '__main__':
    main()
