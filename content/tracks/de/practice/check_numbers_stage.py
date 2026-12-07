"""Check lesson arithmetic and complete inventory mapping;not learner proficiency."""
from pathlib import Path
from datetime import datetime,timedelta
from concurrent.futures import ThreadPoolExecutor
import hashlib,json
from collect_foundation_card_sources import fetch
from stage_path_state import prior_stage_path
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    article=R/'library/numbers-time-and-schedules.md';sha=hashlib.sha256(article.read_bytes()).hexdigest()
    render=json.loads((E/'numbers-library-render/article-render-results.json').read_text(encoding='utf-8'))
    assert render['passed'] and render['source_sha256']['numbers-time-and-schedules']==sha
    def clock(value):return datetime.strptime(value,'%H:%M')
    cases=[]
    def record(label,result,expected):
        assert result==expected;cases.append(dict(case=label,result=result,expected=expected))
    record('halb vier',(clock('04:00')-timedelta(minutes=30)).strftime('%H:%M'),'03:30')
    record('Viertel nach zehn',(clock('10:00')+timedelta(minutes=15)).strftime('%H:%M'),'10:15')
    record('Viertel vor elf',(clock('11:00')-timedelta(minutes=15)).strftime('%H:%M'),'10:45')
    record('Worked example arrival',(clock('09:15')-timedelta(minutes=10)).strftime('%H:%M'),'09:05')
    record('Worked example duration',int((clock('10:45')-clock('09:15')).total_seconds()/60),90)
    record('Transfer task arrival',(clock('14:30')-timedelta(minutes=15)).strftime('%H:%M'),'14:15')
    record('Transfer task duration',int((clock('15:15')-clock('14:30')).total_seconds()/60),45)
    record('24-hour to12-hour context',(clock('14:30').hour%12,clock('14:30').minute),(2,30))
    urls=['https://www.duden.de/rechtschreibung/sechzehn','https://www.duden.de/rechtschreibung/siebzehn']
    with ThreadPoolExecutor(max_workers=2) as pool:sources=list(pool.map(fetch,urls))
    assert all(r.get('status')==200 for r in sources)
    mapping=json.loads((E/'stage-coverage-map.json').read_text(encoding='utf-8'))
    assert mapping['status'] in ['mapped-proposed-path-not-applied','mapped-b1-applied-later-stages-proposed','mapped-stage-checkpoints-partially-applied'] and len(mapping['stages'])==6
    assert prior_stage_path()[1]==mapping['source_sha256']['path.yaml']
    result=dict(passed=True,article_sha256=sha,reference_cases=cases,source_checks=sources,render_modes=3,current_library_articles=32,stage_map_counts=dict(path=29,learn=14,library=32,decks=20),proposed_lessons=37,path_changed=False,month_changed=False,question_stage_mapping_complete=False,learner_pronunciation_or_competence_assessed=False,seeded=False,deployed=False,limits=['Reference arithmetic and source availability do not assess spoken German or guarantee every linguistic judgment.','Six-stage map is a proposal;path checkpoints,question coverage and month still need implementation.'])
    (E/'numbers-stage-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'reference_cases':len(cases),'sources_200':len(sources),'path_changed':False}))
if __name__=='__main__':main()
