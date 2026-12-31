"""Reflow the measured long XMLA URI without changing the URI or article identity."""
from pathlib import Path
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
URI='powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>'

def main():
    receipt=E/'xmla-inline-wrap-amendment.json';assert not receipt.exists()
    path=R/'library/xmla-external-tools.md';before=path.read_text(encoding='utf-8')
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old=next(f for f in initial['source_files'] if f['path']=='library/xmla-external-tools.md')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==old['sha256']
    line='Chuỗi kết nối workspace: `'+URI+'` (tên workspace mã hóa URI); lấy bằng Workspace settings, Premium, Workspace Connection. Dùng như tên server Analysis Services.'
    replacement='Chuỗi kết nối workspace (tên workspace mã hóa URI):\n\n```text\n'+URI+'\n```\n\nLấy bằng Workspace settings, Premium, Workspace Connection. Dùng như tên server Analysis Services.'
    assert before.count(line)==1
    after=before.replace(line,replacement)
    assert after.count(URI)==before.count(URI)==1 and before.split('---',2)[1]==after.split('---',2)[1]
    path.write_text(after,encoding='utf-8')
    receipt.write_text(json.dumps(dict(path='library/xmla-external-tools.md',before_text=before,after_text=after,
        before_sha256=old['sha256'],after_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        changed_fields=['inline URI moved to a fenced text block;URI unchanged'],card_ids_changed=0,question_ids_changed=0,lesson_ids_changed=0,
        scope='Presentation only;not a technical-content review',seeded=False,deployed=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Reflowed XMLA connection string;URI and front matter retained.')

if __name__=='__main__':main()
