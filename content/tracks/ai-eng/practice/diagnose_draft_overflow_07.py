"""Capture the failing proposal UI without weakening the frozen renderer."""
from pathlib import Path
import sys
p=Path(__file__).with_name('render_draft_batch.py')
source=p.read_text(encoding='utf-8')
needle="                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')"
replacement='''                        if page.evaluate('document.documentElement.scrollWidth>innerWidth+2'):
                            page.screenshot(path=str(OUT/'overflow-before-fix.png'),full_page=True)
                            details=dict(index=index,width=width,theme=color,overflow=page.evaluate("Array.from(document.querySelectorAll('*')).filter(e=>e.getBoundingClientRect().right>innerWidth+2).map(e=>({tag:e.tagName,cls:e.className,text:e.innerText?.slice(0,220)}))"))
                            (OUT/'overflow-before-fix.json').write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding='utf-8')
                            raise AssertionError('captured_overflow')'''
assert source.count(needle)==1
sys.argv=[str(p),'07','question-cross-bank-drafts-07']
exec(compile(source.replace(needle,replacement),str(p),'exec'),dict(__name__='__main__',__file__=str(p)))
