"""Insert schema then real-wire sessions before the B5 MCP checkpoint."""
from pathlib import Path
from copy import deepcopy
import yaml,json
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-mcp-oneof-review-01'
def main():
    raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    p=yaml.safe_load(raw);chapter=next(c for c in p['chapters'] if c['id']=='agents-mcp');anchor=next(l for l in chapter['lessons'] if l['id']=='mcp-contract-tests')
    sessions=[
        ('mcp-schema-alternatives','JSON Schema: oneOf không phải anyOf',
         'Đã học required/type và MCP tools/list. Đọc phần Một nhánh/ít nhất một/đúng một cùng schema_contract.py (khoảng 15–18 phút). Ghi số nhánh cho bốn payload và tách parent properties khỏi required trong nhánh. Dùng phần còn lại tự giải thích vì sao hai key không chọn nhánh đầu. Chạy/sửa validator trong giờ thực hành riêng; không đổi oneOf thành anyOf chỉ để test qua.'),
        ('mcp-schema-wire-check','MCP stdio: input sai không chạy business logic',
         'Đã hoàn thành mcp-schema-alternatives. Đọc server/client của bài liên kết (khoảng 17–20 phút). Ghi schema công bố, negotiated protocol và chuỗi counter 1,2,2,2,2,2,3. Phần còn lại giải thích request sai vẫn tới protocol callback nhưng không tăng business counter. Chạy hai process qua client trong giờ thực hành riêng; giữ log khỏi stdout và dùng dữ liệu giả, không model/DB.')
    ]
    additions=[]
    for identifier,title,guide in sessions:
        item=deepcopy(anchor);item.update(id=identifier,title=title,guide=guide,resources=[dict(title='MCP oneOf và kiểm server qua stdio',url='/library/ai-eng/mcp-schema-alternatives')]);additions.append(item)
    i=chapter['lessons'].index(anchor);chapter['lessons'][i:i]=additions
    old=yaml.safe_load(raw);newids={s[0] for s in sessions};assert [l for c in p['chapters'] for l in c['lessons'] if l['id'] not in newids]==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(p,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8');print(json.dumps(dict(passed=True,old_lessons_preserved=80,new_lessons=2)))
if __name__=='__main__':main()
