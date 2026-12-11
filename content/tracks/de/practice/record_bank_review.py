"""Record the manual125-row review with passage evidence and explicit unresolved proposals."""
from pathlib import Path
import hashlib,json
from question_review_state import verified_bank
from record_grammar_initial_review import SKILLS as GRAMMAR_SKILLS
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
VOCAB_SKILLS='''giống trung của Mädchen và hậu tố giảm nhẹ
số nhiều Kinder
số nhiều Äpfel có Umlaut
số nhiều Frauen
nhận diện die Küche giữa bốn danh từ
đối nghĩa giá teuer/billig
đối nghĩa độ lớn âm thanh leise/laut
nghĩa Kühlschrank
giờ Viertel vor acht
giờ halb vier
thứ ngay sau Montag
từ thực phẩm Käse trong bữa sáng
từ chỉ lạnh trong mô tả nhiệt độ
quan hệ Onkel theo nhánh mẹ
nghĩa Rechnung
nghĩa aufstehen
nhận diện từ chỉ hiệu thuốc
tên phòng dành cho một người
từ chỉ bác sĩ trong tình huống đi khám
từ chỉ vé phục vụ chuyến tàu
lời đáp chỉ đường phù hợp câu hỏi
phân loại Mantel là quần áo
phân loại đồ bếp so với các mùa
ledig trong tình trạng hôn nhân
nghĩa sich verspäten theo mẫu Perfekt
nghĩa Wohnung
đối nghĩa kích thước groß/klein
đọc thứ tự ngày và bài lịch đề xuất
quan hệ Großmutter theo nhánh bố
công thức xin hóa đơn trong nhà hàng
nghĩa einkaufen
nghĩa Tablette trong câu minh họa
Gleis trong thông báo tàu
giống đực của Lehrer ở dạng danh từ này
số nhiều Autos
Viertel nach với mốc sieben
nghĩa Urlaub
từ chỉ nóng trong mô tả nhiệt độ'''.splitlines()
READING_TARGETS=[
('thời tiết hiện tại','es regnet fast jeden Tag'),('hoạt động hôm qua','haben ein Schiff besichtigt'),('lời đề nghị cuối thư','zusammen frühstücken'),
('giờ mở cửa thứ Bảy','Samstag: 10.00 – 14.00 Uhr'),('thời hạn mượn','drei Wochen'),('phí đăng ký khác phí muộn','10 Euro im Jahr'),
('số phòng khác tầng','2-Zimmer-Wohnung'),('điều bị cấm trong tin căn hộ','keine Haustiere'),('giờ gọi khác ngày vào ở','ab 18 Uhr'),('hai tiện nghi có bằng chứng',['Aufzug','Balkon']),
('nguyên nhân hủy họp','weil Frau Krause krank ist'),('lịch thay thế','Donnerstag um 14 Uhr'),('vật cần mang','eure Berichte'),
('khu vực có nắng','Im Süden scheint die Sonne'),('mức nhiệt cao nhất','bis zu 24 Grad'),('thay đổi cuối tuần','Am Wochenende wird es kühler'),
('giờ kết thúc bữa sáng','7.00 bis 10.30 Uhr'),('dịch vụ miễn phí','WLAN ist kostenlos'),('khoảng giờ bơi','16 bis 21 Uhr'),
('tần suất từ hai ngày học','dienstags und donnerstags'),('khoản đã bao gồm','Lehrbuch inklusive'),('giờ đăng ký trực tiếp','Mo–Fr 9–12 Uhr'),
('địa điểm khi trời mưa','Wenn es regnet, feiern wir im Wohnzimmer'),('đồ cần mang,không suy thịt','nur etwas zu trinken'),('hạn trả lời khác ngày sinh nhật','Schreib mir bitte bis Sonntag'),
('suy thời gian đóng cửa từ lịch','Mittwoch und Freitag: 8–12 Uhr'),('cách hẹn lịch','Termine bitte telefonisch vereinbaren'),('hướng dẫn ghi trong đoạn','Bei Notfällen rufen Sie bitte die 112 an'),
('lý do từ chối','bei meiner Oma in Dresden'),('lời đề nghị thay thế','zusammen ins Café gehen'),('thời gian còn rảnh','am Sonntag habe ich Zeit'),
('giá phòng khác diện tích','Miete 320 Euro warm'),('cấm thú cưng,trùng mục tiêu R8','Haustiere nicht erlaubt'),('ngày bắt đầu trống phòng','Ab 1. Oktober frei'),
('đọc đúng giá táo','Äpfel 1 kg 1,99 €'),('ngưỡng giao miễn phí','Ab 20 € Einkauf'),('nguyên nhân đến muộn','mein Zug hat Verspätung'),('hành động nhờ người nhận','Bitte sagen Sie dem Chef'),
]
def main():
    bank,stable=verified_bank();pending=json.loads((E/'pending-bank-stem-replacements.json').read_text(encoding='utf-8'));pendingkeys={(r['domain'],r['index']) for r in pending['rows']};edits={(r['domain'],r['index']):r for r in stable['rows']}
    assert len(VOCAB_SKILLS)==38 and len(READING_TARGETS)==38 and len(GRAMMAR_SKILLS)==46
    rows=[];passages={}
    for name,data in bank.items():
        domain=data['domain'];assert hashlib.sha256((R/name).read_bytes()).hexdigest()==pending['source_sha256'][name]
        for i,q in enumerate(data['questions']):
            if domain=='grammar':target=GRAMMAR_SKILLS[i];evidence=['Manual stem/options/answer/explanation review against the reviewed grammar library;initial findings reconciled with the stable-field ledger.']
            elif domain=='vocabulary':target=VOCAB_SKILLS[i];evidence=['Manual lexical sense/usage and answer-option review;targeted lexical sources in bank-review.md.']
            elif domain=='reading':
                target,anchor=READING_TARGETS[i];evidence=anchor if isinstance(anchor,list) else [anchor]
                passage=q['stem'].split('\n\n')[0];assert all(a in passage for a in evidence),(i+1,evidence)
                key=hashlib.sha256(passage.encode()).hexdigest();passages.setdefault(key,[]).append(i+1)
            else:
                target=['cảm ơn,từ chối,lý do và đề xuất lịch khác','kể việc đã làm,thời tiết và cảm nhận','nêu hai vấn đề phòng và xin đổi phòng'][i];evidence=['Manual rubric-to-stem alignment;internal10-point scale,not official Goethe scoring;accepted communicative variants and no unasked task requirements.']
            sid='s_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
            rows.append({'domain':domain,'row':i+1,'id':sid,'stem':q['stem'],'question_sha256':hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),'target':target,'evidence':evidence,'decision':'pending-stem-approval' if (domain,i) in pendingkeys else 'manual-reviewed-current-stem-retained','stable_fields_changed':edits.get((domain,i),{}).get('changed_fields',[]),'difficulty':q['difficulty'],'difficulty3_requires_stage_rubric':q['difficulty']==3})
    assert len(rows)==125 and sum(r['decision']=='pending-stem-approval' for r in rows)==10 and len(passages)==13
    result={'status':'all125-read-ten-stem-proposals-unapplied','manual_rows_reviewed':125,'stable_field_changed_rows':40,'pending_stem_rows':10,'current_ids_changed_by_stable_review':0,'rows':rows,'reading_passage_groups':passages,'semantic_duplicate_groups':[{'domain':'grammar','keep':6,'replace_proposed':36,'target':'ob yes/no embedding'},{'domain':'vocabulary','keep':11,'replace_proposed':28,'target':'same Dienstag adjacency fact'},{'domain':'reading','keep':8,'replace_proposed':33,'target':'Haustiere forbidden in a housing notice'}],'difficulty3_rows':[{'domain':r['domain'],'row':r['row']} for r in rows if r['difficulty3_requires_stage_rubric']],'bank_accepted':False,'seeded':False,'deployed':False,'limits':['Pending approval and stage difficulty/coverage work remain;not a claim of full-track completion.','Shared reading passages contain distinct questions;repeating their context is not counted as a duplicate question by itself.','No real AI writing-grade quality test or official Goethe certification equivalence.']}
    (E/'bank-manual-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'reviewed':125,'pending_stems':10,'duplicate_groups':3,'passages':13,'bank_accepted':False}))
if __name__=='__main__':main()
