"""Local arithmetic, failure controls and unchanged teaching code for LLMOps review."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
import re
import statistics
from run_offline import run_suite
from reference import Implementation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/llmops-question-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def nearest_rank(values, p):
    return sorted(values)[math.ceil(len(values)*p)-1]


def main():
    observations = {}
    suite = run_suite(stage='b6')
    assert suite['passed']
    (OUT / 'bound-regression-suite.json').write_text(json.dumps(suite, indent=2)+'\n', encoding='utf-8')
    required = {'detect-regression', 'rollback', 'trace-no-raw-payload'}
    assert required <= {c['id'] for c in suite['checks'] if c['passed']}
    observations['actual_teaching_regression_suite'] = dict(checks=len(suite['checks']), mutation_detected=True, rollback_passed=True,
        scope='Bound synthetic replay; existing reference/oracles and intentional wrong semantic value. No model/provider quality measured.')

    old = [100]*19 + [10000]
    new = [50]*18 + [3000]*2
    assert statistics.mean(new) < statistics.mean(old)
    assert nearest_rank(new,.95) > nearest_rank(old,.95)
    observations['mean_can_fall_while_p95_rises'] = dict(old_mean=statistics.mean(old), new_mean=statistics.mean(new),
        old_p95=nearest_rank(old,.95), new_p95=nearest_rank(new,.95), sample_count_each=20, simulated_ms=True)
    small = [10,20,100]
    inclusive = statistics.quantiles(small,n=100,method='inclusive')[94]
    assert nearest_rank(small,.95) == 100 and inclusive == 92
    observations['three_observation_quantile_methods'] = dict(nearest_rank_p95=100, inclusive_linear_p95=inclusive,
        production_tail_inference=False)

    # All rates/prices below are deliberately synthetic decimal units, not current API prices.
    base = Decimal('12')/8
    cache_stale = Decimal('8')/4
    monthly_ratio = Decimal('.8')/Decimal('.5')
    assert base == Decimal('1.5') and cache_stale == 2 and monthly_ratio == Decimal('1.6')
    # Failure attempt fee is real within this fixture's assumed accounting contract.
    attempts = [dict(success=True, fee=Decimal('2')),dict(success=False,fee=Decimal('1')),
                dict(success=True,fee=Decimal('3'))]
    actual = sum(a['fee'] for a in attempts)/sum(a['success'] for a in attempts)
    omitted_failure = sum(a['fee'] for a in attempts if a['success'])/sum(a['success'] for a in attempts)
    assert (actual,omitted_failure) == (3,Decimal('2.5'))
    undefined = None if sum(a['success'] for a in [dict(success=False)]) == 0 else 'wrong'
    assert undefined is None
    observations['cost_success_denominators'] = dict(baseline=str(base),stale_cache=str(cache_stale),
        monthly_unit_cost_ratio=str(monthly_ratio), all_attempts_cost_per_success=str(actual),
        incorrectly_omitted_failure_cost=str(omitted_failure), zero_success=None, prices_are_synthetic=True)

    old_easy, old_hard = 90/100,60/100
    new_easy, new_hard = 855/900,5/10
    old_overall,new_overall = 150/200,860/910
    new_balanced = (new_easy+new_hard)/2
    assert new_overall > old_overall and new_balanced < old_overall and new_hard < old_hard
    observations['canary_workload_selection_bias'] = dict(old_balanced=old_overall,new_observed=new_overall,
        new_reweighted_to_equal_easy_hard=new_balanced,old_hard=old_hard,new_hard=new_hard,
        causal_or_statistical_significance_claim=False)

    # Toy biased judge, not LLM inference: selecting first position is inconsistent under swap.
    paired = [('A','B'),('B','A')]
    selected = [pair[0] for pair in paired]
    assert selected == ['A','B']
    consistent = selected[0] == selected[1]
    assert not consistent
    observations['position_judge_selection_negative_control'] = dict(first_order=selected[0],reverse_order=selected[1],
        consistent_pair_count=0,retained_pair_rate=None, all_pair_consistency=0,
        warning='Dropping every disagreement leaves no basis for a retained-subset success claim; toy selector, not a judge model.')

    roots = set(range(20));retrieval = set(range(15))
    assert len(roots) == 20 and len(roots & retrieval)/len(roots) == .75
    observations['required_span_coverage'] = dict(root_spans=20,complete_required_retrieval=15,coverage=.75,
        expected_retrieval_for_all_fixture_tasks=True, actual_otel_collector_used=False)

    # Execute the existing lesson's partial cache-key example, rather than copying its implementation.
    lesson = ROOT/'library/cache-cost-worked-example.md'
    code = re.search(r'```python\s*\n(.*?)\n```',lesson.read_text(encoding='utf-8'),re.S).group(1)
    namespace={};exec(compile(code,str(lesson),'exec'),namespace)
    cache_key=namespace['cache_key']
    key=cache_key('query','A',['billing','support'],'p1','v1','i1')
    assert key == cache_key('query','A',['support','billing'],'p1','v1','i1')
    variants=[('query','B',['billing','support'],'p1','v1','i1'),
              ('query','A',['billing'],'p1','v1','i1'),
              ('query','A',['billing','support'],'p2','v1','i1'),
              ('query','A',['billing','support'],'p1','v2','i1'),
              ('query','A',['billing','support'],'p1','v1','i2')]
    assert all(cache_key(*args)!=key for args in variants)
    observations['unchanged_lesson_cache_key'] = dict(tenant_scope_policy_prompt_index_changes_miss=True,
        scope_order_stable=True,lesson_sha256=sha(lesson),model_config_not_parameterized_in_partial_example=True,
        provider_prefix_cache_called=False, acl_revocation_enforcement_not_proved_by_key_hash=True)

    # Actual limited teaching redactor across serialized nested error/export paths.
    impl=Implementation()
    nested=dict(tool=dict(error='fake@example.invalid api_fake_NESTED'),export=['api_fake_EXPORTED'])
    sanitized=impl.redact(json.dumps(nested))
    assert '@example.invalid' not in sanitized and 'api_fake_' not in sanitized
    assert impl.redact('FAKE-ACCOUNT-0001') == 'FAKE-ACCOUNT-0001'
    observations['limited_redaction_negative_control'] = dict(known_fixture_email_and_key_removed=True,
        unrelated_account_marker_not_covered=True,full_pii_detection=False)

    # Source and answer stay intact; only a proposed clarification is recorded.
    review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
    row=review['rows'][12]
    proposed="Trace xác nhận chunk tài liệu lương ngoài quyền của người dùng đã được retrieval trả về rồi đưa vào context; không có cache hit hay nguồn khác được chèn thêm. Cách sửa đúng ở ranh giới dữ liệu này là gì?"
    new_id='s_'+hashlib.sha1(('ai-eng\0llmops\0'+proposed).encode()).hexdigest()[:16]
    pending=dict(number=13,old_id=row['id'],new_id_if_approved=new_id,old_stem=row['after']['stem'],proposed_stem=proposed,
        reason='Triệu chứng cuối không xác định chắc root cause ở retrieval; thêm evidence để phân biệt cache/packing.',approval_received=False,applied=False)
    (OUT/'pending-stem.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    receipt=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),observations=observations,
        source_sha256=sha(ROOT/'questions/llmops.yaml'),helper_sha256=sha(Path(__file__)),reference_sha256=sha(ROOT/'practice/reference.py'),
        regression_receipt_sha256=sha(OUT/'bound-regression-suite.json'),project_database_writes=0,network_calls=0,external_model_calls=0,
        limits=['Synthetic arithmetic is not a billing statement, provider benchmark or calibrated production p95.',
                'Toy judge swap shows a failure mode; no real judge quality or debiasing effectiveness was measured.',
                'Cache-key example is partial and does not enforce authorization, revocation or provider caching.',
                'Replay mutation and regex checks have explicit fixture scope, not full coverage, PII detection or live-model acceptance.'])
    (OUT/'native-references.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,observations=len(observations),regression_checks=len(suite['checks']))))


if __name__=='__main__':main()
