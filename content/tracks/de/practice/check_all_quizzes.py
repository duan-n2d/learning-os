"""Require actual current-source quiz evidence for every German learn lesson."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    current={p.stem:yaml.safe_load(p.read_text(encoding='utf-8')) for p in (R/'learn').glob('*.yaml')}
    covered=set();configs=set();runs=choices=0
    for batch,count in [('foundation',4),('cases',3),('verbs',4),('final',3)]:
        report=json.loads((E/(batch+'-quiz-check.json')).read_text(encoding='utf-8'))
        assert report['passed'] and not report['page_errors'] and len(report['source_sha256'])==count
        assert not covered&set(report['source_sha256'])
        for slug,sha in report['source_sha256'].items():assert hashlib.sha256((R/'learn'/(slug+'.yaml')).read_bytes()).hexdigest()==sha
        covered|=set(report['source_sha256'])
        assert len(report['quiz_runs'])==count*4 and report['answer_selections']==count*12
        for row in report['quiz_runs']:
            qs=current[row['lesson']]['check'];assert len(qs)==len(row['picked'])==3
            assert row['mode'] in ['desktop','mobile'] and row['real_writes']==0
            score=sum(index==q['answer'] for index,q in zip(row['picked'],qs))
            assert row['score']==score and score in [0,3] and row['saved_fixture_score']==100*score/3
            config=(row['lesson'],row['mode'],score);assert config not in configs;configs.add(config)
            runs+=1;choices+=len(qs)
    assert covered==set(current) and len(covered)==14 and runs==56 and choices==168
    assert configs=={(slug,mode,score) for slug in current for mode in ['desktop','mobile'] for score in [0,3]}
    result={'passed':True,'learn':14,'quiz_runs':runs,'answer_selections':choices,'embedded_questions':sum(len(l['check']) for l in current.values()),'source_hashes_current':True,'correct_all_and_wrong_all_each_viewport':True,'real_writes':0,'seeded':False,'deployed':False,'scope':'Actual React interactions in four recorded batches;finish gate,feedback and fixture score tested for every current lesson','limits':['Does not automatically grade free German production,pronunciation or real exam performance.','These embedded quizzes are separate from semantic review of125 bank questions.']}
    (E/'all-quiz-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
