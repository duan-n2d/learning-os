"""Break a long inline expression into readable chained fragments;keep all lesson IDs."""
from pathlib import Path
import copy,hashlib,json,yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
OLD='Code: `spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").load(path)` rồi `writeStream` vào bảng Delta bronze.'
NEW='Bắt đầu từ `spark.readStream`, lần lượt thêm `.format("cloudFiles")`, `.option("cloudFiles.format", "json")` và `.load(path)`, rồi dùng `writeStream` ghi vào bảng Delta bronze.'

def main():
    receipt=E/'auto-loader-inline-wrap-amendment.json'
    assert not receipt.exists(),'Already applied'
    path=R/'learn/auto-loader-ingestion.yaml';before=path.read_text(encoding='utf-8')
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    original=next(f for f in baseline['files'] if f['path']=='learn/auto-loader-ingestion.yaml')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==original['sha256']
    assert before.count(OLD)==1
    after=before.replace(OLD,NEW)
    old=yaml.safe_load(before);new=yaml.safe_load(after);expected=copy.deepcopy(old)
    expected['steps'][2]['body']=expected['steps'][2]['body'].replace(OLD,NEW)
    assert new==expected and new['id']==old['id']
    path.write_text(after,encoding='utf-8')
    log=dict(path='learn/auto-loader-ingestion.yaml',scope='Presentation only:split one long inline chain into four chained fragments;no exam blueprint or technical claim changed',
             before_text=before,after_text=after,before_sha256=original['sha256'],after_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
             changed_fields=['steps[2].body'],lesson_ids_changed=0,card_ids_changed=0,question_ids_changed=0,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Reflowed one inline expression;all IDs unchanged;technical method chain preserved.')

if __name__=='__main__':main()
