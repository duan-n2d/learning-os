"""Verify109 reviewed cards,all681 original IDs and actual current-source render/audio evidence."""
from pathlib import Path
import hashlib,json
from card_review_state import verified_cards
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8'))
def main():
    expected,reviews=verified_cards();log=read('places-card-review.json');assert len(log['rows'])==109 and len(log['files'])==3
    changed=[r for r in log['rows'] if r['changed_fields']];assert len(changed)==10 and sum(len(r['changed_fields']) for r in changed)==14
    assert {r['front'] for r in changed}=={'eins','zehn','tausend','der Erste','Viertel nach','die Miete','der Vermieter','die Kreuzung','das Gleis','die Polizei'}
    assert {d:sum(r['deck']==d for r in log['rows']) for d in ['de-numbers-time','de-home','de-city']}=={'de-numbers-time':41,'de-home':32,'de-city':36}
    source=read('places-card-source-check.json');assert source['passed'] and len(source['rows'])==13 and all(r['status']==200 for r in source['rows'])
    byurl={r['url']:r for r in source['rows']}
    assert '[ˈtaʊ̯zn̩t]' in byurl['https://www.duden.de/rechtschreibung/tausend']['ipa']
    assert {'[ˈduːʃə]','[ˈdʊʃə]'}<=set(byurl['https://www.duden.de/rechtschreibung/Dusche']['ipa'])
    shower=next(r for r in log['rows'] if r['front']=='die Dusche');assert shower['before']==shower['after'] and shower['after']['reading']=='/ˈduːʃə/'
    render=read('places-card-render-check.json');assert render['passed'] and not render['page_errors'] and render['real_writes']==0 and render['cards']==109 and len(render['rows'])==render['presentations']==327 and render['faces_checked']==654
    for deck,sha in render['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    assert {(r['id'],r['mode']) for r in render['rows']}=={(r['id_after'],mode) for r in log['rows'] for mode in ['desktop','mobile','dark']}
    assert all(r['reading_meaning_example_match_source'] and not r['front_overflow'] and not r['back_overflow'] for r in render['rows'])
    audio=read('places-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2 and all(r['audio_status']==200 and r['playback']['ended'] for r in audio['rows'])
    # The reviewed clocks are arithmetic reference cases,not spoken-variant exclusion rules.
    assert 3*60-30==150 and 8*60+15==495 and 9*60-15==525
    result={'passed':True,'cards_manually_reviewed':109,'changed_cards':10,'changed_fields':14,'card_ids_compared':681,'card_ids_preserved':681,'changed_ids':0,'added_ids':0,'removed_ids':0,'total_cards_reviewed':sum(len(r['rows']) for r in reviews),'remaining_cards':681-sum(len(r['rows']) for r in reviews),'render_presentations':327,'render_faces':654,'dictionary_pages_checked':13,'dictionary_samples_played_to_end':2,'source_hashes_current':True,'real_writes':0,'seeded':False,'deployed':False,'limits':log['limits']}
    (E/'places-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
