"""Content ID/duplicate audit against a snapshot. Read-only; never seeds."""
import argparse, hashlib, json, unicodedata
from pathlib import Path
import yaml


def seed_id(*parts):
    return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def normalized(value):
    return ' '.join(unicodedata.normalize('NFKC',value).casefold().split())


def inventory(root):
    track=yaml.safe_load((root/'track.yaml').read_text(encoding='utf-8-sig'))['id']
    ids={name:set() for name in ['cards','questions','lessons','library','learn']}
    fronts={};stems={};difficulty={}
    for path in (root/'decks').glob('*.yaml'):
        doc=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
        for card in doc['cards']:
            front=card['front'].strip();key=normalized(front)
            assert key not in fronts,(front,fronts.get(key),path.name)
            fronts[key]=path.name;ids['cards'].add(seed_id(doc['id'],front))
    for path in (root/'questions').glob('*.yaml'):
        doc=yaml.safe_load(path.read_text(encoding='utf-8-sig'));domain=doc['domain'];difficulty[domain]=[0,0,0]
        for question in doc['questions']:
            stem=question['stem'].strip();key=normalized(stem)
            assert key not in stems,(stem,stems.get(key),path.name)
            stems[key]=path.name;ids['questions'].add(seed_id(track,domain,stem));difficulty[domain][question.get('difficulty',2)-1]+=1
    for chapter in yaml.safe_load((root/'path.yaml').read_text(encoding='utf-8-sig'))['chapters']:
        for lesson in chapter['lessons']:
            assert lesson['id'] not in ids['lessons'],lesson['id'];ids['lessons'].add(lesson['id'])
    ids['library']={path.stem for path in (root/'library').glob('*.md')}
    ids['learn']={yaml.safe_load(path.read_text(encoding='utf-8-sig'))['id'] for path in (root/'learn').glob('*.yaml')}
    return ids,difficulty


def audit(root,before=None,baseline_ids=None,approved_migrations=None):
    if baseline_ids is not None:
        old={kind:set(values) for kind,values in json.loads(baseline_ids.read_text(encoding='utf-8-sig'))['ids'].items()}
    else:
        old,_=inventory(before)
    current,difficulty=inventory(root)
    replacements=[]
    baseline_uncompared=[]
    if approved_migrations is not None:
        migration_doc=json.loads(approved_migrations.read_text(encoding='utf-8-sig'))
        assert migration_doc['track']==root.name,(migration_doc['track'],root.name)
        replacements=migration_doc['migrations']
        assert len({m['old_id'] for m in replacements})==len(replacements)
        assert len({m['new_id'] for m in replacements})==len(replacements)
        for item in replacements:
            assert seed_id(root.name,item['domain'],item['old_stem'].strip())==item['old_id'],item
            assert seed_id(root.name,item['domain'],item['new_stem'].strip())==item['new_id'],item
            assert item['file']==f"questions/{item['domain']}.yaml",item
            bank=yaml.safe_load((root/item['file']).read_text(encoding='utf-8-sig'))
            replacement=[q for q in bank['questions'] if q['stem']==item['new_stem']]
            assert len(replacement)==1,item
            assert replacement[0]['type']==item['type_preserved'],item
            assert replacement[0]['difficulty']==item['difficulty_preserved'],item
            if item.get('kept_partner_id') is not None:
                assert item['kept_partner_id'] in current['questions'],item
            if item['old_id'] not in old['questions']:
                # This migration is outside the baseline's comparison window.
                # Verify the approved replacement is present, but do not count it
                # as a removal from a snapshot that never contained the old ID.
                assert item['new_id'] in current['questions'],item
                baseline_uncompared.append(item['old_id'])
                continue
            assert item['old_id'] not in current['questions'],item
            assert item['new_id'] in current['questions'] and item['new_id'] not in old['questions'],item
            if item.get('kept_partner_id') is None:
                assert item['old_id']=='s_f842602ff68d6580' and item['new_id']=='s_b83d033683a3e736' and item['approval_date']=='2026-12-05',item
    report={'track':root.name,'method':'seed SHA1 inputs; NFKC/casefold/whitespace duplicate checks',
            'exact_normalized_duplicate_fronts':0,'exact_normalized_duplicate_stems':0,
            'semantic_duplicate_audit':'manual review required; exact matching is not proof of no semantic overlap',
            'difficulty':difficulty,'ids':{},'approved_question_replacements':replacements,
            'approved_migrations_outside_baseline_window':baseline_uncompared}
    for kind in current:
        removed=sorted(old[kind]-current[kind])
        permitted=sorted(m['old_id'] for m in replacements if m['old_id'] in old['questions']) if kind=='questions' else []
        assert removed==permitted,(kind,'unexpected ID removals',removed,permitted)
        report['ids'][kind]={'before':len(old[kind]),'after':len(current[kind]),'preserved':len(old[kind]&current[kind]),
                            'added':len(current[kind]-old[kind]),'removed':removed,
                            'approved_replaced':len(permitted),'unapproved_removed':[]}
    report['passed']=True
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    baseline=parser.add_mutually_exclusive_group(required=True);baseline.add_argument('--before',type=Path);baseline.add_argument('--baseline-ids',type=Path);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--approved-migrations',type=Path,help='Explicit user-approved old/new question ID manifest;all other removals fail')
    args=parser.parse_args();report=audit(args.root,args.before,args.baseline_ids,args.approved_migrations)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
