"""Verify the173-card batch and render coverage of all681 original cards."""
from pathlib import Path
import hashlib,json
from card_review_state import verified_cards
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8'))
def main():
    _,reviews=verified_cards();log=read('structure-card-review.json')
    assert len(log['rows'])==173 and len(log['files'])==5
    assert {d:sum(r['deck']==d for r in log['rows']) for d in ['de-adjectives','de-connectors','de-prepositions','de-grammar-patterns','de-phrases-a2']}=={'de-adjectives':53,'de-connectors':25,'de-prepositions':28,'de-grammar-patterns':29,'de-phrases-a2':38}
    changes=[r for r in log['rows'] if r['changed_fields']];assert len(changes)==99 and sum(len(r['changed_fields']) for r in changes)==104
    readings=[r for r in log['rows'] if 'reading' in r['changed_fields']]
    assert len(readings)==38 and all(r['deck']=='de-phrases-a2' and not r['before'].get('reading') and r['after']['reading'].startswith('/') and r['after']['reading'].endswith('/') for r in readings)
    absent=[r for r in log['rows'] if not r['after'].get('reading')];assert len(absent)==29 and all(r['deck']=='de-grammar-patterns' for r in absent)
    source=read('structure-card-source-check.json');assert source['passed'] and len(source['rows'])==12 and all(r['status']==200 for r in source['rows'])
    assert {r['url'] for r in source['rows']}=={url for r in log['rows'] for url in r['targeted_sources']}
    assert sum(r.get('method')=='Chrome navigation with default certificate validation' for r in source['rows'])==4
    assert not read('structure-card-source-initial-check.json')['passed']
    render=read('card-batch-render-check.json');assert render['status']=='passed' and render['cards']==173
    current_ids={(r['deck'],r['front']):r['id_after'] for r in log['rows']}
    assert {(r['deck'],r['front']):r['id'] for r in render['ids']}==current_ids
    for deck,sha in render['source_sha256'].items():
        assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    rendered=set();presentations=0;faces=0
    for mode in render['modes']:
        assert mode['presentations']==173 and mode['faces_checked']==346 and mode['failed']==0 and len(mode['rows'])==173
        for row in mode['rows']:
            key=(row['id'],mode['mode']);assert key not in rendered;rendered.add(key)
            assert row['front_matches_source'] and row['back_matches_source'] and row['reading_matches_source'] and row['example_matches_source']
            assert not row['front_overflow'] and not row['back_overflow'] and not row['viewport_overflow']
        presentations+=mode['presentations'];faces+=mode['faces_checked']
    assert presentations==519 and faces==1038 and rendered=={(id,mode) for id in current_ids.values() for mode in ['desktop','mobile','dark']}
    assert len(render['samples'])==6
    workspace=R.parents[2]
    for sample in render['samples']:
        assert (workspace/sample['front_screenshot']).is_file() and (workspace/sample['back_screenshot']).is_file()
    audio=read('structure-card-audio-check.json');assert audio['passed'] and len(audio['rows'])==2
    assert all(r['audio_status']==200 and r['playback']['ended'] and r['playback']['error'] is None for r in audio['rows'])
    # Match every original reviewed row,source file and rendered face across six disjoint batches.
    reviewed_ids={r['id_after'] for review in reviews for r in review['rows']};assert len(reviewed_ids)==681
    rendered=set();presentations=0;faces=0;source_decks=set()
    for name in ['foundation','places','daily','life','action']:
        evidence=read(name+'-card-render-check.json');assert evidence['passed'] and not evidence['page_errors'] and evidence['real_writes']==0
        for deck,sha in evidence['source_sha256'].items():
            assert deck not in source_decks;source_decks.add(deck)
            assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
        for row in evidence['rows']:
            key=(row['id'],row['mode']);assert key not in rendered;rendered.add(key)
            assert row['reading_meaning_example_match_source'] and not row['front_overflow'] and not row['back_overflow']
            if row['screenshot']:assert (E/row['screenshot']).is_file()
        presentations+=evidence['presentations'];faces+=evidence['faces_checked']
    for deck,sha in render['source_sha256'].items():
        assert deck not in source_decks;source_decks.add(deck)
    for mode in render['modes']:
        for row in mode['rows']:
            key=(row['id'],mode['mode']);assert key not in rendered;rendered.add(key)
            assert row['front_matches_source'] and row['back_matches_source'] and row['reading_matches_source'] and row['example_matches_source']
            assert not row['front_overflow'] and not row['back_overflow'] and not row['viewport_overflow']
    presentations+=519;faces+=1038
    assert len(source_decks)==20 and rendered=={(id,mode) for id in reviewed_ids for mode in ['desktop','mobile','dark']}
    assert presentations==2043 and faces==4086
    duplicates=read('all-card-example-candidates.json');assert not duplicates['groups']
    for deck,sha in duplicates['source_sha256'].items():assert hashlib.sha256((R/'decks'/(deck+'.yaml')).read_bytes()).hexdigest()==sha
    result=dict(passed=True,cards_manually_reviewed=173,changed_cards=99,changed_fields=104,added_phrase_readings=38,intentionally_no_ipa_vietnamese_prompts=29,card_ids_compared=681,card_ids_preserved=681,changed_ids=0,added_ids=0,removed_ids=0,total_original_cards_reviewed=681,remaining_original_cards_to_read=0,render_presentations=519,render_faces=1038,total_card_render_presentations=2043,total_card_render_faces=4086,source_pages_checked=12,dictionary_samples_played_to_end=2,exact_complete_example_duplicate_groups=0,semantic_uniqueness_proven=False,source_hashes_current=True,real_writes=0,seeded=False,deployed=False,full_track_accepted=False,limits=log['limits'])
    result['scope']='Structure batch173 cards plus aggregate verification of all681 cards;173 is not a remaining count.'
    result['historical_batch_limits']=log['limits']
    result['limits']=['Card source/ID/render evidence only;not a whole-track acceptance decision.','Grad front remains pending;semantic uniqueness is not proven.','Use the current stage/path/month and bank reports for their status;historical batch limits are retained separately.']
    (E/'structure-cards-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
