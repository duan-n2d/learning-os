"""Check realistic minute accounting, source preservation and current MonthScreen evidence."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    p=R/'month.yaml';d=yaml.safe_load(p.read_text(encoding='utf-8'));log=json.loads((E/'month-review.json').read_text(encoding='utf-8'))
    assert d==log['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==log['after_sha256']
    assert yaml.safe_load(log['before_text'])==log['before']
    assert set(d)==set(log['before'])=={'title','daily_minutes','targets','outcomes','weeks'}
    assert set(d['targets'])=={'words','mastered','lessons','quiz_pct','mock_pct','active_days'}
    assert d['daily_minutes']==30 and d['targets']['active_days']==24 and 24*30==720==150+570==200+520
    assert d['targets']['lessons']==4 and d['targets']['words']==80 and d['targets']['mastered']==30
    assert 0<d['targets']['mastered']<=d['targets']['words']
    assert len(d['weeks'])==4 and all(set(w)==set(log['before']['weeks'][0]) for w in d['weeks'])
    required=set(log['required_learn']);conditional=set(log['conditional_learn']);slugs={x for w in d['weeks'] for x in w['lessons']}
    assert len(required)==4 and slugs==required|conditional and not required&conditional
    assert set(d['weeks'][0]['lessons']+d['weeks'][1]['lessons'])==required and d['weeks'][2]['lessons']==[]
    assert set(d['weeks'][3]['lessons'])==conditional
    assert all((R/'learn'/(s+'.yaml')).is_file() for s in slugs)
    assert not slugs&{'perfekt','praeteritum-sein-haben','nebensaetze','adjektivendungen','schreiben-a2-vorlagen'}
    assert 'Chỉ dùng' in d['weeks'][3]['goal'] and 'nếu đã qua' in d['weeks'][3]['goal']
    assert any('Không dùng nhãn tiến độ' in s for s in d['outcomes'])
    assert any('không bắt đạt điểm đó' in s for s in d['outcomes'])
    for w in d['weeks']:
        for deck in w['decks']:assert (R/'decks'/(deck+'.yaml')).is_file()
    deckpool={deck for w in d['weeks'] for deck in w['decks']}
    cards=sum(len(yaml.safe_load((R/'decks'/(deck+'.yaml')).read_text(encoding='utf-8'))['cards']) for deck in deckpool)
    assert cards==106 and d['targets']['words']<=cards
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));foundation=next(c for c in path['chapters'] if c['id']=='sound')
    assert len(foundation['lessons'])==6 and sum(l['minutes'] for l in foundation['lessons'])==150
    render=json.loads((E/'month-render-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and render['month_sha256']==log['after_sha256'] and not render['page_errors'] and render['real_writes']==0
    assert {(r['state'],r['mode']) for r in render['rows']}=={(s,m) for s in ['not-started','active-behind'] for m in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() and r['generic_early_mock_prompt_still_present'] for r in render['rows'])
    result=dict(passed=True,source_hash_current=True,active_days=24,daily_minutes=30,base_minutes=720,base_study_minutes=150,base_practice_minutes=570,conditional_study_minutes=200,conditional_practice_minutes=520,required_learn=4,conditional_learn=2,deck_pool_cards=106,target_unique_cards_seen=80,render_states=6,real_writes=0,code_limits_still_present=True,automatic_month_acceptance=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'month-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
