"""Execute current B2 article code and explicit validation/boundary oracles."""
from pathlib import Path
from contextlib import redirect_stdout
import hashlib
import io
import json
import math
import platform
import re
import pydantic

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b2-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not (OUT/'native.json').exists(), 'Preserve runtime receipts'
    rows, namespaces = [], {}
    for slug, count in [('attention-and-context',2),('ticket-schema-worked-example',3)]:
        blocks = re.findall(r'^```python\n(.*?)^```',(ROOT/f'library/{slug}.md').read_text(encoding='utf-8'),re.M|re.S)
        assert len(blocks) == count
        for number,block in enumerate(blocks,1):
            namespace, output = {'__name__':'__main__'}, io.StringIO()
            with redirect_stdout(output):
                exec(compile(block,slug+f':block-{number}','exec'),namespace)
            rows.append(dict(slug=slug,block=number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))
            namespaces.setdefault(slug, []).append(namespace)
    attention = namespaces['attention-and-context'][0]
    nucleus = namespaces['attention-and-context'][1]['nucleus']
    selected, selected_mass = nucleus([('A','0.40'),('B','0.30'),('C','0.20'),('D','0.10')], '0.75')
    assert [token for token, _ in selected] == ['A','B','C']
    assert str(selected_mass) == '9/10'
    dot = attention['dot']
    try:
        dot([1,0],[1])
    except ValueError as exc:
        assert str(exc) == 'dimension_mismatch'
    else:
        raise AssertionError('dimension boundary lost')
    assert max(attention['corpus'],key=lambda key:dot([1,0],attention['corpus'][key])) == 'refund-v1'
    scores = [dot([0,1],key) for key in attention['keys']]
    exps = [math.exp(score-max(scores)) for score in scores]
    changed = sum(e/sum(exps)*v for e,v in zip(exps,attention['values']))
    assert math.isclose(changed,4.9242343145200195)
    qty = namespaces['ticket-schema-worked-example'][1]
    for value in [0,-1]:
        assert qty['StrictQty'].model_validate({'qty':value}).qty == value
    assert isinstance(True,int) and int(True) == 1
    result = dict(passed=True,python=platform.python_version(),pydantic=pydantic.__version__,python_blocks=rows,
                  extra_oracles=dict(retrieval_query_swap='refund-v1',attention_query_swap=changed,
                                     nucleus_selected=['A','B','C'],nucleus_mass=str(selected_mass),
                                     dimension_mismatch_rejected=True,strict_accepts_zero_and_negative_int=True,
                                     python_bool_is_int_subclass=True),
                  source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['attention-and-context','ticket-schema-worked-example']},
                  helper_sha256=sha(Path(__file__)),real_model_or_embedding_encoder=False,
                  external_api_requests=0,database_writes=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(rows),pydantic=pydantic.__version__,real_model=False)))


if __name__ == '__main__':
    main()
