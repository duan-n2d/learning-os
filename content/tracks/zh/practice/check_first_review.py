"""Check protected IDs,recorded edits and writing-model constraints,without claiming full track review."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    fixes=json.loads((E/'first-question-fixes.json').read_text(encoding='utf-8'))['items']
    writing=json.loads((E/'writing-review.json').read_text(encoding='utf-8'));fixes+=writing['items']
    fixes.append(json.loads((E/'additional-pinyin-fix.json').read_text(encoding='utf-8')))
    assert len(fixes)==len({q['id'] for q in fixes})==22
    amendments=json.loads((E/'rubric-framework-amendments.json').read_text(encoding='utf-8'))
    assert amendments['decision']=='HSK 3.0 selected by user'
    amendment_by_id={row['id']:row for row in amendments['items']}
    assert len(amendment_by_id)==len(amendments['items'])==4
    for row in fixes:
        doc=yaml.safe_load((R/'questions'/row['file']).read_text(encoding='utf-8'));q=doc['questions'][row['index']]
        amendment=amendment_by_id.pop(row['id'],None)
        expected=dict(row['after'])
        if amendment:
            assert amendment['file']==row['file'] and amendment['index']==row['index']
            assert amendment['before_answer']==row['after']['answer']
            assert q['answer']==amendment['after_answer']
            expected['answer']=amendment['after_answer']
        assert q==expected and q['stem']==row['before']['stem'] and q['type']==row['before']['type'] and q['difficulty']==row['before']['difficulty']
        sid='s_'+hashlib.sha1(('zh\0'+doc['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        assert sid==row['id']
    assert not amendment_by_id
    model_counts={}
    for name,model in writing['fictional_model_checks'].items():
        chars=len(re.findall(r'[\u3400-\u4dbf\u4e00-\u9fff]',model['text']));sentences=len(re.findall('[。！？]',model['text']))
        assert chars==model['hanzi_count'] and model['range'][0]<=chars<=model['range'][1]
        assert sentences==model['sentence_count'] and model['sentences'][0]<=sentences<=model['sentences'][1]
        assert all(w in model['text'] for w in model['required'])
        assert any(model['text'] in row['after']['explanation'] for row in writing['items'])
        model_counts[name]={'hanzi':chars,'sentences':sentences}
    # Word counters check only use of given pieces;grammatical alternatives were reviewed manually.
    pieces=[['在','我','学习','汉语','家'],['很','今天','天气','热'],['比','我','他','高'],['一','买','想','我','件','衣服']]
    solutions=[['我在家学习汉语。','在家，我学习汉语。'],['今天天气很热。','天气今天很热。'],['他比我高。','我比他高。'],['我想买一件衣服。']]
    for tokens,variants in zip(pieces,solutions):
        pattern='|'.join(sorted(map(re.escape,tokens),key=len,reverse=True))
        for text in variants:
            bare=re.sub('[，。！？ ]','',text);found=re.findall(pattern,bare)
            assert ''.join(found)==bare and Counter(found)==Counter(tokens)
    edits=json.loads((E/'first-learn-fixes.json').read_text(encoding='utf-8'))['items'];assert len(edits)==5
    latest_file=E/'learn-full-review.json'
    latest={r['slug']:r for r in json.loads(latest_file.read_text(encoding='utf-8'))['rows']} if latest_file.exists() else {}
    for row in edits:
        p=R/'learn'/(row['slug']+'.yaml')
        assert row['before']['id']==row['after']['id']
        if row['slug'] in latest:
            newer=latest[row['slug']]
            assert newer['before']==row['after'] and newer['before_sha256']==row['source_sha256']
            assert yaml.safe_load(p.read_text(encoding='utf-8'))==newer['after']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==newer['after_sha256']
        else:
            assert yaml.safe_load(p.read_text(encoding='utf-8'))==row['after']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==row['source_sha256']
    article=json.loads((E/'first-tone-library-review.json').read_text(encoding='utf-8'));p=R/'library'/(article['slug']+'.md')
    assert p.read_text(encoding='utf-8')==article['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==article['sha256']
    assert 400<=len(article['after'].split())<=900
    normalize=json.loads((E/'pinyin-normalization.json').read_text(encoding='utf-8'))
    assert normalize['passed'] and all(normalize[k] for k in ['accepted_water_inputs_checked','rejected_water_inputs_checked','accepted_female_inputs_checked','rejected_female_inputs_checked'])
    pending=json.loads((E/'pending-question-replacements.json').read_text(encoding='utf-8'));assert pending['status']=='pending-explicit-approval-not-applied'
    for row in pending['migrations']:
        q=yaml.safe_load((R/row['file']).read_text(encoding='utf-8'))['questions'][row['index']]
        assert q['stem']==row['old_stem'] and q['stem']!=row['new_stem']
    audit=json.loads((E/'protected-id-check.json').read_text(encoding='utf-8'));assert audit['passed']
    assert all(not row['removed'] for row in audit['ids'].values())
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'));assert render['passed']
    result={'scope':'First review plus approved-framework rubric clarification','questions_changed_without_stem_changes':22,'rubric_framework_amendments':len(amendments['items']),'writing_rubrics_reviewed':5,'fictional_models':model_counts,'reordering_alternatives_checked':7,'learn_files_changed':5,'tone_article_words':len(article['after'].split()),'current_render':{k:render[k] for k in ['learn','diagram_states','motion_checks','library','library_states']},'protected_ids':{k:v['preserved'] for k,v in audit['ids'].items()},'pending_stem_replacements_not_applied':4,'HSK_framework_pending':False,'HSK_level_mapping_pending':True,'passed':True,'limits':['Chinese grammar and distractors are manually reviewed;assertions do not grade linguistic naturalness.','This first-review check does not cover the remaining library/learn semantics or HSK-level mapping;see separate card and article reports.','No learner listening/speaking assessment,AI grading,D1 writes,seed or deploy.']}
    (E/'first-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
