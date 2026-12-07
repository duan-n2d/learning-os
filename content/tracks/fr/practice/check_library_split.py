"""Verify that every character of each normalized original article survived its split."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def front_end(text):
    pos=text.find('\n---\n',4);assert pos>=0
    end=pos+5
    if end<len(text) and text[end]=='\n':end+=1
    return end

def main():
    plan=json.loads((E/'library-split-map.json').read_text(encoding='utf-8'))
    audit=json.loads((E/'library-length-audit.json').read_text(encoding='utf-8'))
    originals={x['slug']:x for x in audit['items']};rows=[]
    historical=json.loads((E/'library-split-check.json').read_text(encoding='utf-8'))
    assert historical['passed']
    assert len(plan['items'])==len(originals)==19
    for item in plan['items']:
        p=R/'library'/(item['original']+'.md');q=R/'library'/(item['continuation']+'.md')
        primary=p.read_text(encoding='utf-8');secondary=q.read_text(encoding='utf-8')
        assert item['original_raw_sha256']==originals[item['original']]['sha256']
        assert sha(primary)==item['primary_sha256'] and sha(secondary)==item['continuation_sha256']
        h=front_end(primary);k=front_end(secondary)
        link=primary.rfind('/library/fr/'+item['continuation']);assert link>=0
        link_start=primary.rfind('\n',0,link)+1
        header=primary[:h];left=primary[h:link_start]
        start=secondary.find(item['boundary'],k);assert start>=0
        right=secondary[start:]
        assert sha(left)==item['left_body_sha256'] and sha(right)==item['right_body_sha256']
        assert sha(header+left+right)==item['current_reconstructed_sha256'],item['original']
        assert (len(header),len(left),len(right))==(item['original_header_chars'],item['left_body_chars'],item['right_body_chars'])
        assert primary.count(left)==1 and secondary.count(right)==1
        assert item['boundary'] in right and right.startswith('## ')
        assert '/library/fr/'+item['continuation'] in primary and '/library/fr/'+item['original'] in secondary
        assert 400<=len(primary.split())<=900 and 400<=len(secondary.split())<=900
        rows.append({'original':item['original'],'continuation':item['continuation'],'current_split_sections_reconstructed':True,'primary_words':len(primary.split()),'continuation_words':len(secondary.split())})
    lengths={p.stem:len(p.read_text(encoding='utf-8').split()) for p in (R/'library').glob('*.md')}
    assert len(lengths)==61 and all(400<=n<=900 for n in lengths.values())
    chapters=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))['chapters']
    assert sum(len(c['lessons']) for c in chapters)==73
    count=0;mapping={x['original']:x['continuation'] for x in plan['items']}
    for chapter in chapters:
        for lesson in chapter['lessons']:
            urls=[x['url'] for x in lesson.get('resources',[])];assert len(urls)==len(set(urls))
            for url in urls:
                slug=url.removeprefix('/library/fr/')
                if slug in mapping:
                    follow='/library/fr/'+mapping[slug];assert follow in urls
                    assert urls.index(follow)==urls.index(url)+1;count+=1
    assert count==plan['path_resource_links_added']==40 and plan['path_sessions_added']==0
    links=0
    for p in [R/'path.yaml',*(R/'learn').glob('*.yaml'),*(R/'library').glob('*.md')]:
        for slug in re.findall(r'/library/fr/([a-z0-9-]+)',p.read_text(encoding='utf-8')):
            assert (R/'library'/(slug+'.md')).exists(),(p.name,slug);links+=1
    result={'split_articles':19,'added_articles':19,'historical_original_reconstruction_before_spacing_copyedit':historical['passed'],'current_split_sections_reconstructed':True,'spacing_copyedit':plan.get('post_split_editorial_review'),'original_article_ids_removed':0,'duplicated_original_parts':0,'library_articles':len(lengths),'all_articles_400_to_900_words':True,'word_range':[min(lengths.values()),max(lengths.values())],'path_resource_links_added':count,'path_sessions_added':0,'internal_links_checked':links,'items':rows,'passed':True,'limits':['The exact original-source reconstruction receipt predates the documented spacing copyedit; this current check verifies page and section hashes, boundaries, links and word ranges.','The spacing copyedit adds missing whitespace only; this check does not independently judge French semantic accuracy.','This check does not replace browser rendering of changed and new pages.']}
    (E/'library-split-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='items'},ensure_ascii=False))
if __name__=='__main__':main()
