"""Detect exact long paragraph/step-body duplicates;do not infer semantic uniqueness."""
from pathlib import Path
import collections,hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    groups=collections.defaultdict(list);hashes={}
    def add(text,where):
        norm=re.sub(r'\s+',' ',text).strip().casefold()
        if len(norm)>=120:groups[norm].append(where)
    for p in (R/'library').glob('*.md'):
        hashes[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
        body=p.read_text(encoding='utf-8').split('---',2)[2]
        for i,part in enumerate(re.split(r'\n\s*\n',body)):
            if not part.lstrip().startswith(('#','|')):add(part,'library/'+p.stem+':paragraph'+str(i+1))
    for p in (R/'learn').glob('*.yaml'):
        hashes[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
        for i,s in enumerate(yaml.safe_load(p.read_text(encoding='utf-8'))['steps']):add(s['body'],'learn/'+p.stem+':step'+str(i+1))
    duplicates=[{'text':text,'locations':locs} for text,locs in groups.items() if len(locs)>1]
    result={'scope':'Exact whitespace/case-normalized library paragraphs and learn step bodies at least120 characters;tables/headings excluded;not a semantic duplicate audit','library_articles':len(list((R/'library').glob('*.md'))),'learn_lessons':len(list((R/'learn').glob('*.yaml'))),'source_sha256':hashes,'compared_text_units':sum(len(v) for v in groups.values()),'duplicate_groups':duplicates,'passed':not duplicates}
    (E/'lecture-exact-duplicate-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'units':result['compared_text_units'],'duplicate_groups':len(duplicates),'passed':result['passed']}));assert not duplicates
if __name__=='__main__':main()
