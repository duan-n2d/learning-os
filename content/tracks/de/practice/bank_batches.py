"""Explicit append ledger registry; new source batches must be registered deliberately."""
from pathlib import Path
import json
E=Path(__file__).resolve().parent/'runtime-evidence'
SPECS=[
    ('b1',125,13,138,'B1',('grammar','vocabulary')),
    ('b2',138,17,155,'B2',('grammar','vocabulary')),
    ('b3-core',155,20,175,'B3',('grammar','reading')),
    ('b3-vocab-a',175,24,199,'B3',('vocabulary',)),
    ('b3-vocab-b',199,20,219,'B3',('vocabulary',)),
    ('b3-vocab-c',219,3,222,'B3',('vocabulary',)),
    ('b4-grammar',222,10,232,'B4',('grammar',)),
    ('b4-context',232,19,251,'B4',('vocabulary','reading')),
    ('b5-writing',251,7,258,'B5',('writing',)),
    ('b5-reading',258,32,290,'B5',('reading',)),
    ('b6-grammar-a',290,5,295,'B6',('grammar',)),
    ('b6-grammar-b',295,5,300,'B6',('grammar',)),
    ('b6-vocab',300,10,310,'B6',('vocabulary',)),
    ('b6-reading',310,10,320,'B6',('reading',)),
    ('b6-writing',320,10,330,'B6',('writing',)),
]
def applied_batches():
    rows=[];gap=False
    for slug,before,added,after,stage,domains in SPECS:
        path=E/(slug+'-question-additions.json')
        if not path.exists():gap=True;continue
        assert not gap,'Append ledger order has a gap before '+slug
        log=json.loads(path.read_text(encoding='utf-8'))
        assert log['questions_before']==before and log['questions_added']==added and log['questions_after']==after
        assert log['status']=='applied-append-only-no-seed' and len(log['rows'])==added
        rows.append(dict(slug=slug,before=before,added=added,after=after,stage=stage,domains=domains,log=log))
    return rows
def all_new_rows():return [r for b in applied_batches() for r in b['log']['rows']]
def all_new_ids():return [id for b in applied_batches() for id in b['log']['new_ids']]
def current_question_count():
    batches=applied_batches();return batches[-1]['after'] if batches else 125
def added_question_count():return sum(b['added'] for b in applied_batches())
def latest_batch():return applied_batches()[-1]['slug']
def expected_difficulty():
    base=json.loads((E/'bank-difficulty-review.json').read_text(encoding='utf-8'))['after_difficulty']
    return [base[i]+sum(b['log']['added_difficulty'][i] for b in applied_batches()) for i in range(3)]
