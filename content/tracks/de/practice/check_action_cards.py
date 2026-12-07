"""Verify109 action-card reviews,18 added readings and current render evidence."""
from pathlib import Path
import hashlib,json
from card_review_state import verified_cards
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8'))
def main():
    _,reviews=verified_cards();log=read('action-card-review.json')
    assert len(log['rows'])==109 and len(log['files'])==3
    assert {d:sum(r['deck']==d for r in log['rows']) for d in ['de-verbs-50','de-modal-verbs','de-separable-verbs']}=={'de-verbs-50':55,'de-modal-verbs':25,'de-separable-verbs':29}
    changes=[r for r in log['rows'] if r['changed_fields']];assert len(changes)==28 and sum(len(r['changed_fields']) for r in changes)==31
    readings=[r for r in log['rows'] if 'reading' in r['changed_fields']]
    assert len(readings)==18 and all(r['deck']=='de-modal-verbs' and not r['before'].get('reading') and r['after']['reading'].startswith('/') and r['after']['reading'].endswith('/') for r in readings)
    assert len(log['deck_changes'])==1 and log['deck_changes'][0]['field']=='description' and log['deck_changes'][0]['deck']=='de-separable-verbs'
    source=read('action-card-source-check.json');assert source['passed'] and len(source['rows'])==15 and all(r['status']==200 for r in source['rows'])
    assert {r['url'] for r in source['rows']}=={url for r in log['rows'] for url in r['targeted_sources']}
    assert not read('action-card-source-initial-check.json')['passed']
    render=read('action-card-render-check.json');assert render['passed'] and render['cards']==109 and render['presentations']==len(render['rows'])==327 and render['faces_checked']==654
    assert not render['page_errors'] and render['real_writes']==0
    for deck,sha in render['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    assert {(r['id'],r['mode']) for r in render['rows']}=={(r['id_after'],m) for r in log['rows'] for m in ['desktop','mobile','dark']}
    assert all(r['reading_meaning_example_match_source'] and not r['front_overflow'] and not r['back_overflow'] for r in render['rows'])
    assert sum(bool(r['screenshot']) for r in render['rows'])==84
    for row in render['rows']:
        if row['screenshot']:assert (E/row['screenshot']).is_file()
    audio=read('action-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2
    assert all(r['audio_status']==200 and r['playback']['ended'] and r['playback']['error'] is None for r in audio['rows'])
    reviewed=sum(len(r['rows']) for r in reviews)
    result=dict(passed=True,cards_manually_reviewed=109,changed_cards=28,changed_fields=31,added_phrase_readings=18,changed_deck_descriptions=1,card_ids_compared=681,card_ids_preserved=681,changed_ids=0,added_ids=0,removed_ids=0,total_cards_reviewed=reviewed,remaining_cards=681-reviewed,render_presentations=327,render_faces=654,source_pages_checked=15,dictionary_samples_played_to_end=2,source_hashes_current=True,real_writes=0,seeded=False,deployed=False,limits=log['limits'])
    (E/'action-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
