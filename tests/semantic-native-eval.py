"""Small original retrieval evaluation. Uses real Workers AI + a disposable Vectorize index.

Backend: task-owned local D1/Queue on 8794, semantic-native-test-token,
Workers AI binding and the dedicated learning-os-semantic-eval-20261205 index.
This sends ONLY the original synthetic sources below to the embedding service.
It does not assess general answer correctness or use the production learner database.
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

DOCS = [
    ('repeat', 'Xử lý sự kiện lặp', 'Khi nhận lại cùng một sự kiện, thao tác ghi phải bảo đảm chạy nhiều lần vẫn chỉ có một tác động. Dùng khóa duy nhất cho mã sự kiện, và chỉ đánh dấu hoàn tất sau khi đã ghi thành công.'),
    ('tenant', 'Tenant boundaries', 'A query must include the authenticated tenant identifier. The server derives this identity from authentication, never from a model suggestion. A cache entry must also include the tenant scope to prevent another customer from reading it.'),
    ('french', 'Le passé composé en français', 'Le passé composé exprime une action terminée. On utilise un auxiliaire, avoir ou être au présent, suivi du participe passé. Exemple : elle a fini son travail. Les verbes pronominaux utilisent être.'),
    ('grounding', 'Evidence evaluation', 'Evaluate an assistant by checking whether each factual assertion follows from the retrieved passage. A fluent answer can still invent a detail. Keep a fixed set of questions and expected evidence, and test again after changing retrieval.'),
    ('memory', 'Ghi nhớ bền vững', 'Tự trả lời câu hỏi trước khi xem đáp án giúp nhận ra chỗ chưa nhớ. Ôn lại theo khoảng cách tăng dần, ưu tiên phần thường trả lời sai. Đọc đi đọc lại liên tục dễ tạo cảm giác quen thuộc mà chưa tự nhớ được.'),
    ('chinese', '汉语动态助词了', '汉语中，动态助词了通常放在动词后面，表示动作已经完成。例如：我吃了早饭。不能把所有过去发生的事情都机械地加上了；要结合句子的语境和动词。'),
]
CASES = [
    ('repeat', 'How can I avoid writing duplicate records when a message is delivered again?'),
    ('repeat', 'Rendre un traitement rejouable sans créer plusieurs effets pour le même événement'),
    ('tenant', 'Làm sao tránh để người ở công ty này xem được thông tin của công ty khác?'),
    ('tenant', 'How should identity constrain generated database access and cached results?'),
    ('french', 'Kể một việc đã làm xong bằng tiếng Pháp cần trợ động từ nào?'),
    ('grounding', 'How can I detect invented claims in a fluent chatbot response?'),
    ('memory', 'How do I remember material for months instead of constantly rereading it?'),
    ('chinese', 'Khi nào dùng chữ liễu để diễn đạt hành động đã hoàn tất trong tiếng Trung?'),
]


def request(path, body=None, method=None):
    req = urllib.request.Request('http://127.0.0.1:8794/api' + path, data=None if body is None else json.dumps(body, ensure_ascii=False).encode(),
        headers={'Authorization': 'Bearer semantic-native-test-token', 'Content-Type': 'application/json'}, method=method)
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    # Never attach this test to an existing personal corpus.
    assert request('/knowledge')['items'] == [], 'Expected empty task-owned local database'
    assert request('/knowledge/semantic/status')['enabled'] is False
    created = {}
    try:
        for key, title, body in DOCS:
            created[key] = request('/knowledge/sources', {'title': title, 'body': body})['id']
        request('/knowledge/semantic/settings', {'enabled': True, 'confirm_cloud': True})
        start = time.monotonic()
        while True:
            status = request('/knowledge/semantic/status')
            if status['ready'] == len(DOCS):
                break
            assert status['failed'] == 0, status
            assert time.monotonic() - start < 600, status
            time.sleep(2)
        # Vectorize mutations are asynchronous; evaluate after a fixed propagation interval.
        time.sleep(8)
        rows = []
        for key, question in CASES:
            from urllib.parse import quote
            baseline = request('/knowledge/search?q=' + quote(question) + '&mode=keyword')
            tick = time.monotonic()
            hybrid = request('/knowledge/search?q=' + quote(question))
            elapsed = round((time.monotonic() - tick) * 1000)
            def rank(hits):
                return next((i + 1 for i, h in enumerate(hits) if h['source_id'] == created[key]), None)
            rows.append({'expected': key, 'query': question, 'keyword_rank': rank(baseline), 'hybrid_rank': rank(hybrid), 'hybrid_ms': elapsed})
        keyword = sum(r['keyword_rank'] is not None and r['keyword_rank'] <= 3 for r in rows)
        hybrid = sum(r['hybrid_rank'] is not None and r['hybrid_rank'] <= 3 for r in rows)
        result = {'passed': hybrid >= 7 and hybrid > keyword, 'sources': len(DOCS), 'cases': rows,
            'keyword_recall_at_3': f'{keyword}/{len(rows)}', 'hybrid_recall_at_3': f'{hybrid}/{len(rows)}',
            'real_Workers_AI_embeddings': True, 'real_Vectorize': True, 'local_D1_and_Queue': True,
            'production_learner_data_sent': False, 'limits': 'Eight original synthetic retrieval queries, not a general benchmark or answer-quality certification.'}
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps({k: v for k, v in result.items() if k != 'cases'}))
        assert result['passed'], rows
    finally:
        request('/knowledge/semantic/settings', {'enabled': False})
        for source_id in created.values():
            request('/knowledge/sources/' + source_id, method='DELETE')
        # The disposable remote index is deleted by the task after the test, separately.


if __name__ == '__main__':
    main()
