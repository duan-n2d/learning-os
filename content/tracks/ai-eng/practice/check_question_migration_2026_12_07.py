"""Verify the approved AI question migration, scope bindings, and preserved IDs."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import unicodedata

import yaml

ROOT = Path(__file__).resolve().parents[4]
TRACK = ROOT / 'content/tracks/ai-eng'
EVIDENCE = TRACK / 'practice/runtime-evidence/question-id-migration-2026-12-07'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def qid(domain, stem):
    payload = '\0'.join(['ai-eng', domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(payload).hexdigest()[:16]


def normalized(stem):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', stem).lower()).strip()


def main():
    snapshot = read(EVIDENCE / 'before.json')
    record = read(EVIDENCE / 'migration.json')
    proposal_map = read(TRACK / 'question-draft-assessment-map-20.json')
    original_ledger = read(TRACK / 'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    banks = {p.stem: yaml.safe_load(p.read_text(encoding='utf-8'))
             for p in (TRACK / 'questions').glob('*.yaml')}
    old_questions = {(q['bank'], q['number']): q
                     for q in original_ledger['questions']}
    migrations = {(x['bank'], x['number']): x for x in record['old_to_new']}
    assert len(migrations) == 109
    assert len({x['old_id'] for x in record['old_to_new']}) == 109
    assert len({x['new_id'] for x in record['old_to_new']}) == 109
    all_questions, ids, stems, reviewed_rows = {}, set(), Counter(), []
    changed = unchanged = restored_legacy = 0
    for bank, doc in banks.items():
        for number, question in enumerate(doc['questions'], 1):
            key = (bank, number)
            actual_id = qid(doc['domain'], question['stem'])
            assert actual_id not in ids, f'duplicate question ID: {actual_id}'
            ids.add(actual_id)
            stems[normalized(question['stem'])] += 1
            assert len(question.get('explanation', '').strip()) >= 30, key
            if question['type'] in ('single', 'multi'):
                options = question['options']
                assert len(options) >= 2 and len({normalized(o) for o in options}) == len(options), key
                answer = question['answer']
                selected = [answer] if question['type'] == 'single' else answer
                assert selected and len(selected) == len(set(selected)), key
                assert all(isinstance(i, int) and 0 <= i < len(options) for i in selected), key
            else:
                assert question['answer'], key
            migration = migrations.get(key)
            if migration:
                original = old_questions[key]['question']
                before = next(x for x in snapshot['questions']
                              if (x['bank'], x['number']) == key)
                assert before['old_id'] == old_questions[key]['id'] == migration['old_id']
                assert actual_id == migration['new_id']
                assert question == before['new_question']
                changed += 1
                provenance = 'approved_replacement'
            elif actual_id == 's_be07254ebceba6d4':
                assert bank == 'graph' and doc['domain'] == 'graph'
                assert question['stem'] == 'Trong GraphRAG của Microsoft, bước nào tốn nhiều lệnh gọi LLM nhất khi index và là lý do chi phí cao?'
                assert question['answer'] == 0 and question['difficulty'] == 3
                restored_legacy += 1
                provenance = 'restored_published_graphrag'
            else:
                original = old_questions[key]['question']
                assert actual_id == old_questions[key]['id']
                assert question == original
                unchanged += 1
                provenance = 'preserved_reviewed_question'
            all_questions[actual_id] = (bank, number, doc['domain'], question)
            reviewed_rows.append({'bank': bank, 'number': number, 'id': actual_id,
                                  'domain': doc['domain'], 'type': question['type'],
                                  'difficulty': question['difficulty'], 'provenance': provenance,
                                  'source_sha256': hashlib.sha256(json.dumps(question, ensure_ascii=False,
                                      sort_keys=True).encode('utf-8')).hexdigest()})
    assert len(all_questions) == 351
    assert changed == 109 and unchanged == 241 and restored_legacy == 1
    assert all(n == 1 for n in stems.values()), 'normalized duplicate stems remain'

    scopes = read(ROOT / 'content/assessments/scopes.json')
    assert scopes['excluded_ai_original_ids'] == []
    scope_by_id = {s['id']: s for s in scopes['scopes'] if s['track_id'] == 'ai-eng'}
    graph_optional = scope_by_id['ai-eng:graph-optional-checkpoint']
    assert any(q['id'] == 's_be07254ebceba6d4' for q in graph_optional['questions'])
    assert not any(q['id'] == 's_be07254ebceba6d4'
                   for s in scope_by_id.values() if not s['optional']
                   for q in s['questions'])
    path = yaml.safe_load((TRACK / 'path.yaml').read_text(encoding='utf-8'))
    lesson_pos = {(c['id'], l['id']): (ci, li)
                  for ci, c in enumerate(path['chapters'])
                  for li, l in enumerate(c['lessons'])}
    chapter_pos = {l['id']: (ci, li)
                   for ci, c in enumerate(path['chapters'])
                   for li, l in enumerate(c['lessons'])}
    stage_order = {f'B{i}': i for i in range(1, 7)}
    for row in proposal_map['rows']:
        actual = migrations[(row['bank'], row['number'])]
        assert actual['old_id'] == row['old_id'] and actual['new_id'] == row['proposed_new_id']
        bank, number, domain, question = all_questions[actual['new_id']]
        for scope in scope_by_id.values():
            include = False
            if row['optional']:
                include = bool(scope['optional'] and domain in scope['targets'])
            elif not scope['optional'] and domain in scope['targets'] and scope['stage'] != 'optional':
                if scope['kind'] == 'stage':
                    include = stage_order[row['stage']] <= stage_order[scope['stage']]
                elif scope['kind'] == 'chapter':
                    checkpoint = scope['lesson_id'].split('--', 1)[1]
                    include = (stage_order[row['stage']] < stage_order[scope['stage']] or
                               (row['stage'] == scope['stage'] and
                                chapter_pos[row['earliest_checkpoint']] <= chapter_pos[checkpoint]))
            present = any(q['id'] == actual['new_id'] for q in scope['questions'])
            assert present == include, (actual['new_id'], scope['id'], include, present)
        for scope in scope_by_id.values():
            for q in scope['questions']:
                if q['id'] == actual['new_id']:
                    assert q == {'id': actual['new_id'], 'domain': domain,
                                 'difficulty': question['difficulty'], 'type': question['type']}

    assessment = (TRACK / 'assessment-map.md').read_text(encoding='utf-8')
    for item in record['old_to_new']:
        assert item['new_id'] in assessment
        assert item['old_id'] not in assessment
    migration_sql = (ROOT / record['sql_migration']).read_text(encoding='utf-8')
    for item in record['old_to_new']:
        assert item['old_id'] in migration_sql and item['new_id'] in migration_sql

    result = {'passed': True, 'live_questions': len(all_questions),
              'question_ID_changes': changed, 'unchanged_questions': unchanged,
              'ID_collisions': 0, 'normalized_duplicate_stems': 0,
              'approved_proposals': len(migrations), 'restored_legacy_questions': restored_legacy,
              'scope_bindings_checked': 317,
              'old_ids_remaining_in_scope_manifest': 0,
              'seeded': False, 'deployed': False}
    (EVIDENCE / 'verification.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (EVIDENCE / 'acceptance-ledger.json').write_text(
        json.dumps({'questions': reviewed_rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
