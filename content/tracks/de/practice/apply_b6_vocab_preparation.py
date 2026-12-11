"""Insert one prerequisite lesson; preserve every existing path lesson and ID."""
from pathlib import Path
import copy, hashlib, json, yaml
from stage_path_state import prior_stage_path

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
SLUG = 'b6-vocabulary-perspective-and-process'
LESSON = dict(
    id='goethe-vocabulary-review', title='Ôn từ theo vai, góc nhìn và trạng thái', minutes=25,
    guide='''Điều kiện vào: qua B5; đã học đại từ, phủ định, Perfekt và các tình huống mua hàng/nhà ở/đi lại.

Đọc bài “Ôn từ vựng theo vai, góc nhìn và trạng thái hành động” khoảng 18 phút. Với mỗi tình huống, ghi người thực hiện, đối tượng và phần đã hoặc chưa biết. Chỉ ghi điều được nói rõ; để trống phần chưa biết.

Dành 7 phút làm phiếu Tuan cuối bài trước khi xem đối chiếu. Ghi bốn chỗ sai trong bản nháp, sửa đủ và dẫn cụm Đức làm căn cứ. Tự kiểm đạt ít nhất 3/4; nếu sai, quay lại đúng mục kennen/wissen, suchen/finden hoặc lernen/unterrichten rồi làm một bản ghi mới.

Ngân hàng vocabulary chưa tự lọc theo B6. Bấm domain chỉ là ôn chung, không chứng minh đã qua mốc này; mốc B6 cuối vẫn yêu cầu phiếu tích hợp, sản phẩm viết và nhật ký sửa.

Phiên này là 25 phút học có hướng dẫn, không gộp thêm thời gian viết/đối thoại vào cùng 25 phút. B6 tăng từ 75 lên 100 phút học; 6 giờ thực hành dự kiến vẫn tách riêng. Giữ hồ sơ Lan của các bậc trước để dùng tiếp ở mốc cuối.''',
    resources=[dict(title='Ôn từ vựng theo vai, góc nhìn và trạng thái hành động',
                    url='/library/de/' + SLUG)],
    deck='de-verbs-50', domain='vocabulary')


def main():
    receipt = E / 'b6-vocab-preparation-path.json'
    assert not receipt.exists(), 'Already applied'
    path = R / 'path.yaml'
    prior_stage_path()
    raw = path.read_bytes()
    before = yaml.safe_load(raw.decode('utf-8'))
    previous = json.loads((E/'b6-path-review.json').read_text(encoding='utf-8'))
    assert before == previous['after'] and hashlib.sha256(raw).hexdigest() == previous['after_sha256']
    old = {l['id']:l for c in before['chapters'] for l in c['lessons']}
    assert len(old) == 37 and LESSON['id'] not in old
    after = copy.deepcopy(before)
    chapter = next(c for c in after['chapters'] if c['id'] == 'goethe')
    index = next(i for i,l in enumerate(chapter['lessons']) if l['id']=='goethe-practice-material')
    chapter['lessons'].insert(index, copy.deepcopy(LESSON))
    new = {l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert set(new)-set(old) == {LESSON['id']} and all(new[k]==v for k,v in old.items())
    assert all(c['lessons'][-1]['id'] == c['id']+'-checkpoint' for c in after['chapters'])
    article = R/'library'/(SLUG+'.md')
    assert article.is_file()
    path.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    log = dict(status='applied-no-seed', before=before, after=after,
               before_text=raw.decode('utf-8'), before_sha256=hashlib.sha256(raw).hexdigest(),
               after_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               existing_ids_preserved=37, new_ids=[LESSON['id']], changed_guide_ids=[],
               old_path_minutes=925, new_path_minutes=950,
               old_b6_study_minutes=75, new_b6_study_minutes=100, practice_hours_changed=0,
               new_library=[dict(slug=SLUG,sha256=hashlib.sha256(article.read_bytes()).hexdigest())],
               seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Added one prerequisite lesson; all37 existing lessons unchanged;38 lessons/950minutes.')


if __name__ == '__main__':
    main()
