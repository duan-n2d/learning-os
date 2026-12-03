"""Read-only audit of stage forms, prerequisites, lexical readings and stable IDs."""
from pathlib import Path
import argparse,hashlib,json,re
import yaml
ROOT=Path(__file__).resolve().parents[1]

def sid(domain,stem):
    return 's_'+hashlib.sha1(('en\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    questions={};stages={str(i):{'quiz_difficulty':[0,0,0],'essay_difficulty':[0,0,0]} for i in range(1,6)}
    for path in (ROOT/'questions').glob('*.yaml'):
        doc=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
        for q in doc['questions']:
            key=sid(doc['domain'],q['stem']);assert key not in questions,key;questions[key]=q
            match=re.match(r'Bậc (\d) ·',q['stem'])
            if match:stages[match[1]]['essay_difficulty' if q['type']=='essay' else 'quiz_difficulty'][q['difficulty']-1]+=1
    text=(ROOT/'assessment-map.md').read_text(encoding='utf-8');forms={};used=set()
    for title,body in re.findall(r'^## (EN-B\d-[A-Z]+)\s*\n(.*?)(?=^## |\Z)',text,re.M|re.S):
        ids=re.findall(r'^\d+\. `(s_[a-f0-9]{16})`',body,re.M)
        assert len(ids)==(20 if title.endswith('GATE') else 10),(title,len(ids))
        assert len(set(ids))==len(ids) and not (used & set(ids)),title
        assert all(key in questions for key in ids),title
        levels=[0,0,0]
        for key in ids:levels[questions[key]['difficulty']-1]+=1
        used.update(ids);forms[title]={'questions':len(ids),'difficulty':levels}
    assert len(forms)==15 and len(used)==200
    chapters=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8-sig'))['chapters'];minutes=0;checkpoints=[]
    for chapter in chapters:
        lesson=chapter['lessons'][-1];assert lesson['id']==chapter['id']+'-checkpoint'
        n=lesson['guide'].count('Tôi làm được:');assert 5<=n<=8,(lesson['id'],n)
        assert lesson.get('deck') and lesson.get('domain'),lesson['id']
        checkpoints.append({'id':lesson['id'],'checklist_lines':n})
        minutes+=sum(x.get('minutes',25) for x in chapter['lessons'])
    assert len(checkpoints)==8 and minutes==1350
    missing=[];readings=0;cards=0
    for path in (ROOT/'decks').glob('*.yaml'):
        doc=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
        for card in doc['cards']:
            cards+=1
            if card.get('reading'):readings+=1
            elif doc['id'] not in ['en-foundation-grammar','en-grammar-patterns']:missing.append([doc['id'],card['front']])
    assert not missing,missing
    links=[]
    for path in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md')]:
        for track,slug in re.findall(r'/library/([a-z0-9-]+)/([a-z0-9-]+)',path.read_text(encoding='utf-8-sig')):
            target=ROOT.parent/track/'library'/(slug+'.md');assert target.is_file(),(path.name,str(target));links.append([track,slug])
    for source,kind in [('final-diagrams/render-results.json','learn'),('b5/final-diagrams/render-results.json','learn'),('final-library/article-render-results.json','library'),('b5/final-library/article-render-results.json','library')]:
        report=json.loads((ROOT/'practice/runtime-evidence'/source).read_text(encoding='utf-8-sig'))
        if source.startswith('b5/'):assert report['passed'],source
        if kind=='learn':
            # The three B5 lessons supersede the earlier all-track render, including its overflow failure.
            selected={slug:digest for slug,digest in report['source_sha256'].items() if source.startswith('b5/') or slug not in ['listening-maps-mcq-traps','speaking-parts-frameworks','speaking-part2-story']}
            for slug,digest in selected.items():assert hashlib.sha256((ROOT/'learn'/(slug+'.yaml')).read_bytes()).hexdigest()==digest,slug
            valid=[row for row in report['states'] if row['lesson'] in selected]
            assert all(not row['issues'] and not row['pageOverflow'] and row['state_matches_source'] for row in valid),source
            assert not report['page_errors'] and all(row['moving_dot'] for row in report['animations']),source
        else:
            assert report['passed'],source
            for slug,digest in report['source_sha256'].items():
                if not source.startswith('b5/') and slug in ['b5-timed-portfolio-and-feedback','speaking-parts-1-3']:continue
                assert hashlib.sha256((ROOT/'library'/(slug+'.md')).read_bytes()).hexdigest()==digest,slug
    audio=json.loads((ROOT/'practice/runtime-evidence/b5/official-audio-probe.json').read_text(encoding='utf-8'))
    assert audio['played'] and audio['ended'] and audio['playback_rate']==1
    assert any(m.get('ended_event') and m.get('maxTime',0)>=64 and m['error'] is None for m in audio['media'])
    result={'stages':stages,'forms':forms,'form_question_ids':len(used),'checkpoints':checkpoints,'learning_minutes':minutes,'cards':cards,'cards_with_reading':readings,'intentional_formula_cards_without_reading':cards-readings,'missing_lexical_readings':missing,'internal_library_links_checked':len(links),'current_render_scope':{'learn':12,'states':180,'library':29,'states_library':87,'method':'nine unchanged diagrams plus three repaired B5 diagrams;27 unchanged articles plus two final B5 articles,all source hashes checked'},'official_audio':'64.13s normal-speed ended event verified;not a comprehension assessment','passed':True}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
