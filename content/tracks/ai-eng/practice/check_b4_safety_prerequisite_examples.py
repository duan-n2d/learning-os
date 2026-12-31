"""Run safety teaching fixtures, browser sinks and bind the real Excel observation."""
from pathlib import Path
from contextlib import redirect_stdout
import hashlib
import io
import json
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b4-safety-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not (OUT/'native.json').exists(), 'Preserve earlier receipts'
    rows,spaces,code = [],{},{}
    for slug,count in [('pii-rights-bias',3),('injection-boundaries',1)]:
        text = (ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        blocks = re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)
        assert len(blocks) == count
        for number,block in enumerate(blocks,1):
            namespace,output = {'__name__':'__main__'},io.StringIO()
            with redirect_stdout(output):
                exec(compile(block,slug+f':block-{number}','exec'),namespace)
            rows.append(dict(slug=slug,block=number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))
            spaces[slug,number] = namespace
            code[slug,number] = block
    cases = []
    consent = spaces['pii-rights-bias',1]
    policy,grant,request = consent['may_process'],consent['grant'],consent['request']
    assert not policy(grant,**dict(request,subject='other'))
    assert policy(grant,**dict(request,now=199))
    cases.extend([dict(name='subject_mismatch_denied',passed=True),dict(name='one_tick_before_expiry_allowed',passed=True)])
    restore = code['pii-rights-bias',2]
    for case,amended,expected in [
        ('wrong_ledger_version',restore.replace("'version': 7", "'version': 6"),'ledger_version_mismatch'),
        ('replay_failure',restore.replace("restored.execute('DELETE FROM derived WHERE source_id=?', (source_id,))",
            "restored.execute('DELETE FROM derived WHERE source_id=?', (source_id,))\n            raise RuntimeError('simulated_replay_failure')"),'simulated_replay_failure')]:
        namespace = {'__name__':'__main__'}
        try:
            exec(compile(amended,case,'exec'),namespace)
        except (RuntimeError,ValueError) as exc:
            assert str(exc) == expected
            assert namespace['ready'] is False
            try:
                namespace['read_sources']()
            except RuntimeError as gate:
                assert str(gate) == 'restore_gate_closed'
            else:
                raise AssertionError('gate opened after failure')
        else:
            raise AssertionError('fault did not fail')
        cases.append(dict(name=case,expected_error=expected,read_gate_closed=True,passed=True))
    fpr = spaces['pii-rights-bias',3]['false_positive_rate']
    assert fpr({'fp':0,'tn':10}) == 0 and fpr({'fp':10,'tn':0}) == 1
    cases.extend([dict(name='fpr_no_false_positive',passed=True),dict(name='fpr_all_negatives_flagged',passed=True)])
    csv_bytes = spaces['injection-boundaries',1]['csv_text'].encode('utf-8')
    assert (OUT/'spreadsheet-demo.csv').read_bytes() == csv_bytes
    consumer = json.loads((OUT/'excel-consumer-python.json').read_text(encoding='utf-8'))
    assert consumer['passed'] and consumer['owned_excel_process_exited']
    assert consumer['helper_sha256'] == sha(ROOT/'practice/check_excel_csv_consumer.py')
    assert consumer['csv_sha256'] == sha(OUT/'spreadsheet-demo.csv')
    assert consumer['xlsx_sha256'] == sha(OUT/'excel-text-python.xlsx')
    assert len(consumer['cases']) == 5 and consumer['cases'][0]['has_formula']
    assert all(not case['has_formula'] for case in consumer['cases'][-2:])
    html = re.findall(r'^```html\n(.*?)^```',(ROOT/'library/injection-boundaries.md').read_text(encoding='utf-8'),re.M|re.S)
    assert len(html) == 1
    browser_cases,errors,network = [],[],[]
    purify = ROOT.parents[2]/'node_modules/dompurify/dist/purify.min.js'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            page = browser.new_page()
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('console',lambda msg:errors.append(msg.text) if msg.type=='assert' else None)
            page.route('**/*',lambda route:(network.append(route.request.url),route.abort()))
            page.set_content(html[0])
            assert page.locator('#answer').inner_text() == '<b data-probe="format">Hoan tien trong 7 ngay</b>'
            assert page.locator('#answer b').count() == 0
            browser_cases.append(dict(name='article_html_text_sink',passed=True))
            payload = '<img src="data:image/png;base64,broken" onerror="window.demo=1"><b>ok</b>'
            page.evaluate('(raw)=>{window.demo=0;document.getElementById("answer").textContent=raw}',payload)
            assert page.locator('#answer img').count() == 0 and page.evaluate('window.demo') == 0
            browser_cases.append(dict(name='text_sink_does_not_create_handler',passed=True))
            page.evaluate('(raw)=>{document.getElementById("answer").innerHTML=raw}',payload)
            page.wait_for_function('window.demo===1')
            browser_cases.append(dict(name='unsafe_innerhtml_positive_control_sets_only_local_probe',passed=True))
            page.add_script_tag(path=str(purify))
            version = page.evaluate('DOMPurify.version')
            safe = page.evaluate('(raw)=>DOMPurify.sanitize(raw,{ALLOWED_TAGS:["b"],ALLOWED_ATTR:[]})',payload)
            assert safe == '<b>ok</b>'
            page.evaluate('(safe)=>{window.demo=0;document.getElementById("answer").innerHTML=safe}',safe)
            assert page.locator('#answer b').inner_text() == 'ok'
            assert page.locator('#answer img').count() == 0 and page.evaluate('window.demo') == 0
            browser_cases.append(dict(name='restricted_sanitizer_keeps_allowed_b_and_removes_img',passed=True))
        finally:
            browser.close()
    assert not errors and not network
    result = dict(passed=True,python_blocks=rows,boundary_cases=cases,browser_cases=browser_cases,
                  source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['pii-rights-bias','injection-boundaries']},
                  helper_sha256=sha(Path(__file__)),real_excel_receipt_sha256=sha(OUT/'excel-consumer-python.json'),
                  dompurify_version=version,dompurify_script_sha256=sha(purify),page_errors=errors,
                  browser_external_network_requests=network,legal_compliance_assessed=False,
                  distributed_restore_or_all_xss_paths_verified=False,
                  production_or_app_database_writes=0,real_ai_requests=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(rows),boundary_cases=len(cases),browser_cases=len(browser_cases),excel_cases=5,dompurify=version)))


if __name__ == '__main__':
    main()
