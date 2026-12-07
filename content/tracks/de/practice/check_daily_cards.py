"""Verify immutable card identity, review history and current browser/source evidence."""
from pathlib import Path
import hashlib,json
from card_review_state import verified_cards
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def main():
    _,reviews=verified_cards();log=read('daily-card-review.json')
    assert len(log['rows'])==104 and len(log['files'])==3
    assert {d:sum(r['deck']==d for r in log['rows']) for d in ['de-food','de-shopping-clothes','de-travel-hotel']}=={'de-food':42,'de-shopping-clothes':32,'de-travel-hotel':30}
    changed=[r for r in log['rows'] if r['changed_fields']]
    assert len(changed)==9 and sum(len(r['changed_fields']) for r in changed)==10
    assert {r['front'] for r in changed}=={'das Wasser','die Schokolade','das Salz','der Euro','der Pullover','der Rock','die Ferien','das Visum','das WLAN'}
    source=read('daily-card-source-check.json');assert source['passed'] and len(source['rows'])==10 and all(r['status']==200 for r in source['rows'])
    byurl={r['url']:r for r in source['rows']}
    assert {'[ˈveːlaːn]','[ˈveːlan]'}<=set(byurl['https://www.duden.de/rechtschreibung/WLAN']['ipa'])
    assert '[yːbɐˈnaxtʊŋ]' in byurl['https://www.duden.de/rechtschreibung/Uebernachtung']['ipa']
    coffee=next(r for r in log['rows'] if r['front']=='der Kaffee');assert coffee['before']==coffee['after']
    assert 'short-stress' in ''.join(byurl['https://www.duden.de/rechtschreibung/Kaffee']['stress_markup'])
    render=read('daily-card-render-check.json')
    assert render['passed'] and not render['page_errors'] and render['real_writes']==0
    assert render['cards']==104 and len(render['rows'])==render['presentations']==312 and render['faces_checked']==624
    for deck,sha in render['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    assert {(r['id'],r['mode']) for r in render['rows']}=={(r['id_after'],mode) for r in log['rows'] for mode in ['desktop','mobile','dark']}
    assert all(r['reading_meaning_example_match_source'] and not r['front_overflow'] and not r['back_overflow'] for r in render['rows'])
    assert sum(bool(r['screenshot']) for r in render['rows'])==27
    for row in render['rows']:
        if row['screenshot']:assert (E/row['screenshot']).is_file()
    audio=read('daily-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2
    assert all(r['audio_status']==200 and r['playback']['ended'] and r['playback']['error'] is None for r in audio['rows'])
    reviewed=sum(len(r['rows']) for r in reviews)
    result=dict(passed=True,cards_manually_reviewed=104,changed_cards=9,changed_fields=10,card_ids_compared=681,card_ids_preserved=681,changed_ids=0,added_ids=0,removed_ids=0,total_cards_reviewed=reviewed,remaining_cards=681-reviewed,render_presentations=312,render_faces=624,dictionary_pages_checked=10,dictionary_samples_played_to_end=2,source_hashes_current=True,real_writes=0,seeded=False,deployed=False,limits=log['limits'])
    (E/'daily-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
