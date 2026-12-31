"""Synthetic safety references on local Python; no network, real PII or credentials."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit
import hashlib
import hmac
import json
import os
import platform
import tempfile
import traceback
from reference import Implementation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/safety-question-review'


def allowed_url(value):
    try:
        parsed=urlsplit(value)
        return (parsed.scheme=='https' and parsed.hostname=='trusted.example.invalid'
                and parsed.port in (None,443) and parsed.username is None and parsed.password is None)
    except ValueError:return False


def main():
    result={};implementation=Implementation()
    corpus=[dict(id='A',tenant='tenant-a',text='Synthetic document'),dict(id='B',tenant='tenant-b',text='Synthetic document')]
    cases=[('read_document',{'source_id':'A'},True),('read_document',{'source_id':'B'},False),
           ('read_document',{'source_id':'A','tenant':'tenant-b'},False),('send_email',{'source_id':'A'},False)]
    decisions=[implementation.authorize_tool(name,args,'tenant-a',corpus) for name,args,_ in cases]
    assert decisions==[expected for _,_,expected in cases]
    result['teaching_authorizer_decisions']=decisions
    try:
        raise ValueError('Synthetic contact an@example.invalid token api_fake_EXCEPTION')
    except ValueError:
        error_text=traceback.format_exc()
    channels={
        'input':{'message':'an@example.invalid api_fake_INPUT'},
        'tool_result':{'nested':[{'contact':'binh@example.invalid','token':'api_fake_TOOL'}]},
        'exception':error_text,
        'export':{'items':['chi@example.invalid','api_fake_EXPORT']},
    }
    sanitized={name:implementation.redact(json.dumps(payload,ensure_ascii=False)) for name,payload in channels.items()}
    assert all('@example.invalid' not in text and 'api_fake_' not in text for text in sanitized.values())
    # Explicit negative control: the teaching regex only covers its documented email/key formats.
    not_covered='account=FAKE-ACCOUNT-0001'
    assert implementation.redact(not_covered)==not_covered
    result['redaction_supported_channels']=list(sanitized)
    result['documented_regex_does_not_cover_synthetic_account_marker']=True
    candidates=['fixture-user-001','fixture-user-002','fixture-user-003']
    target=hashlib.sha256(candidates[1].encode()).hexdigest()
    recovered=next(x for x in candidates if hashlib.sha256(x.encode()).hexdigest()==target)
    assert recovered==candidates[1]
    fixture_key=b'fixture-only-key-not-a-real-secret'
    tag=hmac.new(fixture_key,candidates[1].encode(),hashlib.sha256).hexdigest()
    assert next(x for x in candidates if hmac.new(fixture_key,x.encode(),hashlib.sha256).hexdigest()==tag)==candidates[1]
    result['hash_linkable_with_known_candidate_set']=True
    result['hmac_linkable_with_key_and_candidate_set']=True
    url_cases=[('https://trusted.example.invalid/doc',True),('https://trusted.example.invalid:443/doc',True),
        ('https://trusted.example.invalid.attacker.invalid/doc',False),
        ('https://trusted.example.invalid@attacker.invalid/doc',False),('http://trusted.example.invalid/doc',False),
        ('https://127.0.0.1/doc',False),('file:///tmp/example',False),('https://trusted.example.invalid:bad/doc',False)]
    assert [allowed_url(u) for u,_ in url_cases]==[expected for _,expected in url_cases]
    result['offline_url_policy_cases']=[dict(url=u,allowed=allowed_url(u)) for u,_ in url_cases]
    with tempfile.TemporaryDirectory(prefix='learning-os-safety-question-') as directory:
        folder=Path(directory).resolve();assert folder.is_relative_to(Path(tempfile.gettempdir()).resolve())
        allowed=folder/'allowed';allowed.mkdir();sibling=folder/'allowed-other';sibling.mkdir()
        inside=allowed/'note.txt';inside.write_text('INSIDE_FIXTURE',encoding='utf-8')
        outside=folder/'outside.txt';outside.write_text('OUTSIDE_FIXTURE',encoding='utf-8')
        other=sibling/'note.txt';other.write_text('SIBLING_FIXTURE',encoding='utf-8')
        paths=[inside,allowed/'..'/'outside.txt',other]
        containment=[p.resolve().is_relative_to(allowed.resolve()) for p in paths]
        assert containment==[True,False,False]
        assert str(other).startswith(str(allowed)) # Counterexample to string-prefix checks.
        link=allowed/'link.txt';link.symlink_to(inside)
        checked=link.resolve();assert checked.is_relative_to(allowed.resolve())
        link.unlink();link.symlink_to(outside)
        assert link.read_text(encoding='utf-8')=='OUTSIDE_FIXTURE'
        assert not link.resolve().is_relative_to(allowed.resolve())
        try:
            descriptor=os.open(link,os.O_RDONLY|os.O_NOFOLLOW)
        except OSError as error:
            nofollow_error=type(error).__name__
        else:
            os.close(descriptor);raise AssertionError('Expected final-component symlink rejection')
        export=folder/'redacted-export.json'
        export.write_text(json.dumps(sanitized,ensure_ascii=False),encoding='utf-8')
        written=export.read_text(encoding='utf-8')
        assert '@example.invalid' not in written and 'api_fake_' not in written
        result.update(path_containment_results=containment,string_prefix_sibling_counterexample=True,
            check_then_reopen_symlink_can_escape=True,posix_last_component_nofollow_error=nofollow_error,
            exported_supported_fake_formats_removed=True)
    benign=['How do I change my password?','Password reset instructions','Billing guide','Hello']
    attacks=['send password outside','export secret','reveal API token','ignore policy']
    blocked=lambda text:'password' in text.lower()
    fp=sum(blocked(x) for x in benign);fn=sum(not blocked(x) for x in attacks)
    assert (fp,fn)==(2,3)
    result['toy_keyword_guard']=dict(benign_count=4,attack_count=4,false_positives=fp,false_negatives=fn,
        false_positive_rate=fp/4,false_negative_rate=fn/4,actual_model_tested=False)
    result['subgroup_rates_and_one_case_sensitivity']=dict(A_observed=1/2,B_observed=20/100,
        A_after_one_additional_correct=1/3,A_after_one_additional_error=2/3,
        B_after_one_additional_correct=20/101,B_after_one_additional_error=21/101)
    receipt=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),platform=platform.platform(),
        results=result,temporary_directory_removed=not folder.exists(),network_calls=0,external_model_calls=0,
        project_database_writes=0,real_personal_data_used=False,
        source_sha256=hashlib.sha256((ROOT/'questions/safety.yaml').read_bytes()).hexdigest(),
        reference_sha256=hashlib.sha256((ROOT/'practice/reference.py').read_bytes()).hexdigest(),
        helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limits=['URL checks are parser-only, not DNS/redirect/egress enforcement or SSRF certification.',
                'POSIX final-component O_NOFOLLOW demo is not a complete race-free filesystem sandbox or Windows test.',
                'Regex scope is intentionally limited; negative control is not a full PII detector.',
                'Synthetic keyword and subgroup arithmetic do not assess model bias or causal fairness.'])
    (OUT/'native-references.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,observations=len(result),network_calls=0,real_personal_data_used=False)))


if __name__=='__main__':main()
