"""Verify121 reviewed cards and expose the unresolved factual front error."""
from pathlib import Path
import hashlib,json
from card_review_state import verified_cards,sid
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8'))
def main():
    expected,reviews=verified_cards();log=read('life-card-review.json')
    assert len(log['rows'])==121 and len(log['files'])==4
    assert {d:sum(r['deck']==d for r in log['rows']) for d in ['de-weather-seasons','de-health-body','de-hobbies','de-work-school']}=={'de-weather-seasons':29,'de-health-body':31,'de-hobbies':27,'de-work-school':34}
    changed=[r for r in log['rows'] if r['changed_fields']]
    assert len(changed)==9 and sum(len(r['changed_fields']) for r in changed)==10
    assert {r['front'] for r in changed}=={'der Finger','die Krankheit','das Fieber','der Husten','der Ausflug','schwimmen','gern','der Lebenslauf','die Schule'}
    proposal=read('pending-grad-card-migration.json');assert proposal['status']=='pending-not-applied'
    assert hashlib.sha256((R/proposal['file']).read_bytes()).hexdigest()==proposal['source_sha256']
    assert expected[proposal['file']]['cards'][proposal['index']]==proposal['before']
    assert proposal['before']['front']=='das Grad' and proposal['proposed']['front']=='der Grad'
    assert proposal['old_id']==sid('de-weather-seasons','das Grad') and proposal['new_id']==sid('de-weather-seasons','der Grad')
    source=read('life-card-source-check.json');assert source['passed'] and len(source['rows'])==11 and all(r['status']==200 for r in source['rows'])
    ids=next(r for r in source['rows'] if 'ids-mannheim' in r['url']);assert ids['method']=='Chrome navigation with default certificate validation'
    assert not read('life-card-source-initial-check.json')['passed']
    render=read('life-card-render-check.json');assert render['passed'] and render['cards']==121 and render['presentations']==len(render['rows'])==363 and render['faces_checked']==726
    assert not render['page_errors'] and render['real_writes']==0
    for deck,sha in render['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    assert {(r['id'],r['mode']) for r in render['rows']}=={(r['id_after'],mode) for r in log['rows'] for mode in ['desktop','mobile','dark']}
    assert all(r['reading_meaning_example_match_source'] and not r['front_overflow'] and not r['back_overflow'] for r in render['rows'])
    assert sum(bool(r['screenshot']) for r in render['rows'])==27
    for row in render['rows']:
        if row['screenshot']:assert (E/row['screenshot']).is_file()
    audio=read('life-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2
    assert all(r['audio_status']==200 and r['playback']['ended'] and r['playback']['error'] is None for r in audio['rows'])
    reviewed=sum(len(r['rows']) for r in reviews)
    result=dict(passed=True,scope='Review/preservation/runtime evidence,not acceptance of erroneous Grad front',cards_manually_reviewed=121,changed_cards=9,changed_fields=10,card_ids_compared=681,card_ids_preserved=681,changed_ids=0,added_ids=0,removed_ids=0,total_cards_reviewed=reviewed,remaining_cards=681-reviewed,unresolved_card_front_errors=1,batch_accepted=False,render_presentations=363,render_faces=726,source_pages_checked=11,dictionary_samples_played_to_end=2,source_hashes_current=True,real_writes=0,seeded=False,deployed=False,limits=log['limits'])
    (E/'life-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
