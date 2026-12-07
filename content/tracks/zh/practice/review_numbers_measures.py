"""Apply the manually reviewed, ID-preserving numbers/classifiers batch once."""
from pathlib import Path
import copy, hashlib, json, os, re, yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'

def main():
    target = E / 'card-review-numbers-measures.json'
    assert not target.exists(), 'This authoring batch has already been applied.'
    rows = []
    for deck in ['zh-numbers-time', 'zh-measure-words']:
        p = R / 'decks' / (deck + '.yaml')
        raw = (Path(os.environ['TEMP']) / 'zh-review-before/decks' / p.name).read_text(encoding='utf-8')
        doc = yaml.safe_load(raw)
        original = copy.deepcopy(doc)
        by_front = {c['front']: c for c in doc['cards']}
        if deck == 'zh-numbers-time':
            changes = {
                '二': {'example': '我有二十本书。 Wǒ yǒu èrshí běn shū. (Tôi có hai mươi quyển sách.)'},
                '两': {'back': 'hai; thường dùng trước lượng từ như 两杯茶. Khi đếm, đọc hàng chục hoặc số thứ tự dùng 二: 一、二、三; 二十; 第二. Không đổi mọi 二 thành 两.'},
                '八': {'example': '我想买八个苹果。 Wǒ xiǎng mǎi bā ge píngguǒ. (Tôi muốn mua tám quả táo.)'},
                '千': {'example': '这张桌子一千块。 Zhè zhāng zhuōzi yì qiān kuài. (Cái bàn này một nghìn tệ.)'},
                '块': {'example': '苹果五块钱一斤。 Píngguǒ wǔ kuài qián yì jīn. (Táo năm tệ mỗi 500 g, theo đơn vị 斤 dùng ở Trung Quốc đại lục.)'},
                '日': {'example': '我的生日是十月一日。 Wǒ de shēngrì shì shí yuè yī rì. (Sinh nhật tôi là ngày 1 tháng 10.)'},
                '上午': {'back': 'buổi sáng, trước buổi trưa; không có mốc bắt đầu 9 giờ cố định. Ranh giới với 早上 tùy ngữ cảnh (danh từ thời gian).'},
                '点': {'back': 'giờ trong cách nói thời điểm: 八点 = 8 giờ, 八点半 = 8 giờ rưỡi; không mang nghĩa đúng giờ. Chỉ thời lượng dùng 小时: 两个小时 = hai tiếng.'},
            }
            for front, fields in changes.items():
                by_front[front].update(fields)
        else:
            glosses = {
                '只': '猫 mèo; 鸟 chim; 手 bàn tay',
                '张': '纸 giấy; 桌子 bàn; 床 giường; 照片 ảnh',
                '条': '路 đường; 河 sông; 鱼 cá; 裙子 váy',
                '杯': '茶 trà; 咖啡 cà phê; 牛奶 sữa',
                '瓶': '水 nước; 啤酒 bia; 药 thuốc',
                '碗': '米饭 cơm; 汤 canh; 面条 mì',
                '把': '伞 ô; 刀 dao; 钥匙 chìa khóa',
                '双': '鞋 giày; 筷子 đũa; 手 bàn tay',
                '位': '老师 giáo viên; 客人 khách; 医生 bác sĩ',
                '辆': '车 xe; 自行车 xe đạp; 公共汽车 xe buýt',
                '部': '电影 phim; 手机 điện thoại; 电视剧 phim truyền hình',
                '层': '楼 nhà/lầu, như 三层楼: tòa nhà ba tầng',
                '节': '课 tiết học',
                '种': '菜 món ăn/rau; 颜色 màu sắc; 方法 phương pháp',
                '遍': '读 đọc; 写 viết; 看 xem — đếm lượt làm trọn, không phải danh từ đứng sau lượng từ',
                '斤': '水果 trái cây; 肉 thịt; 米 gạo',
                '米': '距离 khoảng cách; 高度 chiều cao — đại lượng đo bằng mét, không phải danh từ phải ghép sau 米',
                '元': '元 là đơn vị tiền; 块 là cách gọi khẩu ngữ tương ứng trong ngữ cảnh giá tiền này',
                '片': '面包 bánh mì; 药 thuốc viên; 云 mây',
                '朵': '花 hoa; 云 mây',
                '棵': '树 cây; 草 cỏ',
                '首': '歌 bài hát; 诗 bài thơ',
                '份': '工作 công việc; 报纸 báo; 饭 suất cơm',
                '场': '比赛 trận thi đấu; 电影 buổi chiếu phim: chǎng. Với 雨 (mưa), từ điển 汉典 ghi cháng: 一场雨 yī cháng yǔ; không suy mọi cụm 场 đều đọc chǎng',
                '台': '电脑 máy tính; 电视 tivi; 机器 máy móc',
                '间': '房间 phòng; 教室 phòng học',
                '封': '信 thư; 电子邮件 thư điện tử',
                '顿': '饭 bữa ăn',
                '趟': '去 đi; 来 đến — động từ chỉ di chuyển, như 去一趟: đi một chuyến',
                '支': '笔 bút; 歌 bài hát (cũng gặp 一支歌; 首 là lượng từ thông dụng để học với bài hát)',
                '套': '房子 nhà/căn hộ; 衣服 quần áo; 书 sách',
            }
            replacements = {
                '只': 'con (nhiều loài động vật, không chỉ con nhỏ); chiếc đơn lẻ trong một cặp, đối chiếu 双 là cả đôi. Đây là lượng từ zhī, khác phó từ 只 zhǐ = chỉ.',
                '把': 'lượng từ thường dùng với ghế, ô, dao, chìa khóa; tay cầm là gợi nhớ cho nhiều cụm, không phải quy tắc áp dụng cho mọi vật.',
                '斤': 'đơn vị khối lượng; 1 市斤 = 500 g ở Trung Quốc đại lục, nên 两斤 = 1 kg. Không dịch thành cân Việt Nam (1 kg) hoặc mặc định áp dụng cùng khối lượng ở mọi vùng.',
                '米': 'mét, đơn vị chiều dài trong ví dụ này; cùng chữ 米 còn có nghĩa gạo trong ngữ cảnh khác. Hán Việt MỄ là âm của chữ, không phải nghĩa của đơn vị.',
                '元': 'đơn vị tiền viết 元; trong giá nhân dân tệ ở ví dụ này thường gọi khẩu ngữ là 块. 元 không tự là tên đầy đủ của mọi đồng tiền có đơn vị này.',
                '场': 'trận, buổi; đọc chǎng trong hoạt động văn nghệ/thể thao như trận bóng hoặc buổi chiếu phim; chọn âm theo cụm, không chỉ nhìn chữ riêng lẻ.',
            }
            for c in doc['cards']:
                front = c['front']
                # Move the original nested annotation to the back, preserving every collocation.
                cut = c['example'].rfind(' (')
                assert cut > 0 and c['example'].endswith('))'), front
                c['example'] = c['example'][:cut] + ')'
                c['back'] = replacements.get(front, c['back']).rstrip('.') + '. Cụm/cách dùng: ' + glosses[front] + '.'
            for front, hv in {'只':'CHÍCH', '碗':'UYỂN', '棵':'KHỎA', '趟':'THẢNG', '套':'SÁO'}.items():
                by_front[front]['han_viet'] = hv
            by_front['斤']['example'] = '我买两斤苹果。 Wǒ mǎi liǎng jīn píngguǒ. (Tôi mua 1 kg táo: 两斤 theo đơn vị ở Trung Quốc đại lục.)'
        # Retain existing YAML formatting and touch only changed scalar fields.
        for index, (before, after) in enumerate(zip(original['cards'], doc['cards'])):
            changed = [k for k in ['back','reading','han_viet','example','tags'] if before.get(k) != after.get(k)]
            for field in changed:
                assert field != 'tags'
                if field in before:
                    old = '    ' + field + ': ' + json.dumps(before[field], ensure_ascii=False)
                    new = '    ' + field + ': ' + json.dumps(after[field], ensure_ascii=False)
                    assert raw.count(old) == 1, (after['front'], field)
                    raw = raw.replace(old, new, 1)
                else:
                    anchor = '  - front: ' + json.dumps(before['front'], ensure_ascii=False) + '\n'
                    assert raw.count(anchor) == 1
                    raw = raw.replace(anchor, anchor + '    ' + field + ': ' + json.dumps(after[field], ensure_ascii=False) + '\n', 1)
            rows.append({'deck':deck, 'index':index, 'front':before['front'],
                         'id':'s_'+hashlib.sha1((deck+'\0'+before['front'].strip()).encode()).hexdigest()[:16],
                         'before':before,'after':after,'changed_fields':changed,
                         'review_scope':'All fields manually read;meaning,pronunciation,translation and collocations reviewed;original HSK tags retained pending framework decision.'})
        assert yaml.safe_load(raw) == doc
        assert yaml.safe_load(p.read_text(encoding='utf-8')) in [original, doc], 'Unexpected concurrent edit'
        p.write_text(raw, encoding='utf-8')
    target.write_text(json.dumps({'scope':'40 numbers/time and31 classifier original cards;no front/ID changes','rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'reviewed':len(rows),'changed':sum(bool(r['changed_fields']) for r in rows)}))

if __name__ == '__main__': main()
