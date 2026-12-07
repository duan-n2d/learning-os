"""Compare every card to the original snapshot and verify scoped current render/audio evidence."""
from pathlib import Path
import hashlib,json,yaml
from card_review_state import verified_cards
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def sid(deck,front):return 's_'+hashlib.sha1((deck+'\0'+front.strip()).encode()).hexdigest()[:16]
def main():
    expected,later_reviews=verified_cards();log=read('foundation-card-review.json');assert len(log['rows'])==65 and len(log['files'])==2
    initial=read('foundation-card-initial-reading.json');snapshot=read('initial-source-snapshot.json')['files'];oldids=[];newids=[];changed=[];unreviewed=0
    for p in (R/'decks').glob('*.yaml'):
        a=yaml.safe_load(p.read_text(encoding='utf-8'));b=yaml.safe_load(snapshot['decks/'+p.name]);assert a['id']==b['id'] and len(a['cards'])==len(b['cards'])
        for i,(x,y) in enumerate(zip(b['cards'],a['cards'])):
            old=sid(b['id'],x['front']);new=sid(a['id'],y['front']);oldids.append(old);newids.append(new);assert old==new and x['front']==y['front']
            matches=[r for r in log['rows'] if r['deck']==a['id'] and r['index']==i]
            if matches:
                row=matches[0];assert x==row['before'] and y==row['after'] and old==row['id_before']==row['id_after']
                assert row['changed_fields']==[k for k in y if y[k]!=x.get(k)] and row['review_note']
                if row['changed_fields']:changed.append(row)
            else:assert y==expected['decks/'+p.name]['cards'][i];unreviewed+=1
    assert len(oldids)==len(newids)==len(set(newids))==681 and oldids==newids and len(changed)==4 and unreviewed==616
    assert {(r['deck'],r['front'],tuple(r['changed_fields'])) for r in changed}=={('de-greetings','Hallo',('reading',)),('de-greetings','Ich komme aus Vietnam.',('reading',)),('de-family','die Geschwister',('back',)),('de-family','ledig',('back','example'))}
    for f in log['files']:
        p=R/f['path'];assert p.read_text(encoding='utf-8')!=f['before_text'] and hashlib.sha256(p.read_bytes()).hexdigest()==f['after_sha256']
        assert f['before_text']==snapshot[str(Path(f['path'])).replace('\\','/')]
        deck=p.stem;assert f['before_sha256']==next(r['source_sha256'] for r in initial['rows'] if r['deck']==deck)
    source=read('foundation-card-source-check.json');assert source['passed'] and len(source['rows'])==10
    byurl={r['url']:r for r in source['rows']};assert all(r['status']==200 for r in source['rows'])
    assert '[ˈhalo]' in byurl['https://www.duden.de/rechtschreibung/hallo']['ipa']
    assert '[vi̯ɛtˈnam]' in byurl['https://www.duden.de/rechtschreibung/Vietnam']['ipa']
    render=read('foundation-card-render-check.json');assert render['passed'] and not render['page_errors'] and render['real_writes']==0
    assert render['cards']==65 and render['presentations']==len(render['rows'])==195 and render['faces_checked']==390
    for deck,sha in render['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    assert {(r['id'],r['mode']) for r in render['rows']}=={(r['id_after'],mode) for r in log['rows'] for mode in ['desktop','mobile','dark']}
    assert all(r['reading_meaning_example_match_source'] and not r['front_overflow'] and not r['back_overflow'] for r in render['rows'])
    audio=read('foundation-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2
    assert all(r['audio_status']==200 and r['playback']['ended'] and r['playback']['error'] is None for r in audio['rows'])
    result={'passed':True,'cards_manually_reviewed':65,'changed_cards':4,'changed_fields':5,'card_ids_compared':681,'card_ids_preserved':681,'added_ids':0,'removed_ids':0,'changed_ids':0,'other616_cards_unchanged_in_foundation_batch':True,'later_reviewed_cards':sum(len(r['rows']) for r in later_reviews[1:]),'render_presentations':195,'render_faces':390,'dictionary_pages_checked':10,'dictionary_samples_played_to_end':2,'reading_meaning_example_matches_current_source':True,'real_writes':0,'seeded':False,'deployed':False,'limits':[log['limits'][0],'This batch covers65 cards;subsequent changes are strictly reconstructed from the places and daily review ledgers.']}
    (E/'foundation-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
