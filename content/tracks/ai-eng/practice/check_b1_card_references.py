"""Synthetic B1 references: Python data handling, actual local HTTPX and metric oracles."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from urllib.parse import urlencode,parse_qs
import csv
import hashlib
import importlib.metadata
import json
import random
import threading
import time
import httpx
import jsonschema

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b1-card-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    results={}
    absent=json.loads('{}');present=json.loads('{"due_date":null}')
    assert 'due_date' not in absent and 'due_date' in present and present['due_date'] is None
    assert json.loads('{"due_date":""}')['due_date'] != present['due_date']
    results['null_missing_empty']=dict(missing_has_key=False,null_has_key=True,empty_string_not_null=True)
    def unique_keys(pairs):
        out={}
        for key,value in pairs:
            if key in out:raise ValueError('duplicate key')
            out[key]=value
        return out
    duplicate='{"amount":10,"amount":20}'
    assert json.loads(duplicate)=={'amount':20}
    try:json.loads(duplicate,object_pairs_hook=unique_keys)
    except ValueError:pass
    else:raise AssertionError('Duplicate-key guard not exercised')
    results['duplicate_json_key_policy']=dict(default_python_last_value=20,explicit_duplicate_guard_rejected=True)
    encoded=urlencode({'q':'A&B'})
    assert encoded=='q=A%26B' and parse_qs(encoded)=={'q':['A&B']}
    results['query_value_encoding']=dict(encoded=encoded,round_trip='A&B')
    source=b'\xef\xbb\xbfcustomer_id,note\r\n0012,"one,two"\r\n'
    parsed=list(csv.DictReader(StringIO(source.decode('utf-8-sig'),newline='')))
    assert parsed==[{'customer_id':'0012','note':'one,two'}]
    assert str(int(parsed[0]['customer_id']))!='0012'
    results['csv_and_identity']=dict(quoted_comma_one_field=True,bom_removed_by_declared_decoder=True,
        text_id='0012',destructive_integer_conversion='12')
    schema=dict(type='object',required=['amount'],properties=dict(amount=dict(type='number')))
    try:jsonschema.validate({'amount':'ten'},schema)
    except jsonschema.ValidationError:pass
    else:raise AssertionError('Wrong amount type accepted')
    jsonschema.validate({'amount':999999999},schema)
    results['schema_not_business_truth']=dict(non_numeric_rejected=True,large_number_accepted_by_type_only_schema=True)

    now=datetime(2026,1,1,tzinfo=timezone.utc)
    http_date=parsedate_to_datetime('Thu, 01 Jan 2026 00:02:00 GMT')
    assert (http_date-now).total_seconds()==120
    assert int('120')==120 and 120>5
    results['retry_after_formats_and_deadline']=dict(delay_seconds=120,http_date_seconds=120,remaining_budget=5,decision='stop or reschedule, not sleep past task deadline')
    waits=[min(2**n,4) for n in range(5)]
    assert waits==[1,2,4,4,4]
    rng=random.Random(42);jitter=[round(rng.uniform(0,1),2) for _ in range(100)]
    assert 1<len(set(jitter))<len(jitter)
    results['backoff_and_jitter']=dict(capped_waits=waits,jitter_clients=100,distinct_rounded_delays=len(set(jitter)),
        collisions_remain=True,simulated_not_actual_retry_scheduling=True)

    released=threading.Event()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path=='/stream':
                self.send_response(200);self.send_header('Content-Length','4');self.end_headers()
                try:
                    self.wfile.write(b'a');self.wfile.flush()
                    for value in [b'b',b'c',b'd']:
                        released.wait(.4);self.wfile.write(value);self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError):pass
            elif self.path=='/stall':
                self.send_response(200);self.send_header('Content-Length','1');self.end_headers()
                released.wait(3)
            elif self.path=='/rate':
                self.send_response(429);self.send_header('Retry-After','120');self.end_headers();self.wfile.write(b'rate limited')
            else:
                self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'not-json')
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    server.daemon_threads=True
    thread=threading.Thread(target=server.serve_forever,kwargs={'poll_interval':.05},daemon=True);thread.start()
    base='http://127.0.0.1:'+str(server.server_port)
    try:
        with httpx.Client(trust_env=False,timeout=httpx.Timeout(4,connect=1,read=.8)) as client:
            start=time.monotonic();response=client.get(base+'/stream');elapsed=time.monotonic()-start
            assert response.text=='abcd' and elapsed>.8
            try:client.get(base+'/stall',timeout=httpx.Timeout(3,read=.1))
            except httpx.ReadTimeout:pass
            else:raise AssertionError('Stalled network read did not raise ReadTimeout')
            released.set()
            invalid=client.get(base+'/invalid-json');assert invalid.status_code==200
            try:invalid.json()
            except json.JSONDecodeError:pass
            else:raise AssertionError('Invalid JSON unexpectedly parsed')
            rate=client.get(base+'/rate');assert rate.status_code==429 and rate.headers['retry-after']=='120'
            results['real_httpx_loopback']=dict(httpx_version=importlib.metadata.version('httpx'),
                read_timeout_seconds=.8,successful_stream_wall_seconds=elapsed,total_can_exceed_read_timeout=True,
                stalled_read_raised=True,http_200_and_json_header_did_not_validate_body=True,rate_header_received=True,
                server_external_access=False)
    finally:
        released.set();server.shutdown();server.server_close();thread.join(3)
    assert not thread.is_alive()

    # Explicit positive class 1, ten synthetic tickets.
    truth=[1,1,1,0,0,0,0,0,0,0];pred=[1,1,0,1,0,0,0,0,0,0]
    tp=sum(y==p==1 for y,p in zip(truth,pred));fp=sum(y==0 and p==1 for y,p in zip(truth,pred))
    fn=sum(y==1 and p==0 for y,p in zip(truth,pred));tn=sum(y==p==0 for y,p in zip(truth,pred))
    assert (tp,fp,fn,tn)==(2,1,1,6)
    precision=Fraction(tp,tp+fp);recall=Fraction(tp,tp+fn);f1=2*precision*recall/(precision+recall)
    assert precision==recall==f1==Fraction(2,3)
    assert Fraction(18,20)>Fraction(1,2) and 2>1
    results['classification_metric_oracle']=dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=str(precision),recall=str(recall),f1=str(f1),
        higher_precision_can_have_more_fp=dict(old_tp=1,old_fp=1,new_tp=18,new_fp=2),
        zero_denominator_convention_must_be_declared=True,sklearn_runtime_used=False)
    train=[0]*95+[1]*5;majority=Counter(train).most_common(1)[0][0]
    test=[0]*95+[1]*5;predicted=[majority]*100
    assert sum(p==y for p,y in zip(predicted,test))/100==.95
    assert sum(p==y==1 for p,y in zip(predicted,test))==0
    results['majority_baseline']=dict(label_learned_from_train=majority,test_accuracy=.95,urgent_recall=0,test_labels_used_to_choose_class=False)
    pairs=[(f'C{i}',i%2) for i in range(8) for _ in range(2)]
    naive_train=pairs[::2];naive_test=pairs[1::2]
    assert {g for g,_ in naive_train}&{g for g,_ in naive_test}=={f'C{i}' for i in range(8)}
    grouped_train=pairs[:8];grouped_test=pairs[8:]
    assert not {g for g,_ in grouped_train}&{g for g,_ in grouped_test}
    memorized=dict(naive_train)
    assert all(memorized[g]==y for g,y in naive_test)
    assert all(g not in dict(grouped_train) for g,_ in grouped_test)
    results['group_leakage_control']=dict(row_split_overlapping_groups=8,group_split_overlapping_groups=0,
        row_split_memorizer_score=1.0,unseen_group_score_not_inferred=True)
    training_mean=(10+20)/2;leaky_mean=(10+20+1000)/3
    assert training_mean==15 and leaky_mean!=training_mean
    results['fold_preprocessing_and_feature_time']=dict(training_mean=training_mean,full_data_leaky_mean=leaky_mean,
        future_resolution_available_at_prediction=False,actual_fit_or_training_model_used=False)
    labels_a=[0]*10;labels_b=[0]*10;actual=[1]*10
    assert labels_a==labels_b and sum(a==y for a,y in zip(labels_a,actual))==0
    results['agreement_not_accuracy']=dict(raw_agreement=1.0,both_annotator_accuracy=0,synthetic_counterexample=True,
        separate_card_example_raw_agreement='8/10=80%')
    assert Fraction(2,10)==Fraction(1,5) and Fraction(8,10)==Fraction(4,5)
    results['slice_and_task_denominators']=dict(short_message_failures=2,short_message_total=10,slice_error_rate=.2,
        task_successes=8,timeouts=2,task_success_rate=.8,conditional_success_of_completed=1.0)

    review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
    receipt=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),observations=results,
        source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),project_database_writes=0,
        external_model_calls=0,network_scope='Actual temporary loopback HTTP server/client only; no provider or public endpoint',
        temporary_http_server_closed=True,
        limits=['Synthetic metrics and leakage counterexamples, not a trained model or learner skill assessment.',
                'HTTPX timeout behavior checked on loopback, not latency/SLA of a production provider or all HTTP clients.',
                'Definitions such as virtualenv, pinning and secret scanning were reviewed against documentation; no sandbox/security certification.',
                'Fixed fixtures and mocks do not prove live service/model quality or every possible parser failure.'])
    (OUT/'native-references.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,observation_groups=len(results),http_server_closed=True,external_model_calls=0)))


if __name__=='__main__':main()
