"""Render every step with the actual app UI; intercept API only, never seed D1."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import yaml
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright


MEASURE = r"""svg => {
  const vb = svg.viewBox.baseVal;
  const rect = r => ({x:r.x,y:r.y,w:r.width,h:r.height});
  const issues = [];
  const nodes = [...svg.querySelectorAll('.diagram__node')].map(g => {
    const b=g.querySelector('rect').getBBox(), t=g.querySelector('text').getBBox();
    const m=g.transform.baseVal.consolidate().matrix;
    const label=g.textContent.trim();
    if(t.x < b.x-.25 || t.y < b.y-.25 || t.x+t.width > b.x+b.width+.25 || t.y+t.height > b.y+b.height+.25)
      issues.push({kind:'node-text-outside-box',label,box:rect(b),text:rect(t)});
    const out={label,x:b.x+m.e,y:b.y+m.f,w:b.width,h:b.height};
    if(out.x<-.1 || out.y<-.1 || out.x+out.w>vb.width+.1 || out.y+out.h>vb.height+.1)
      issues.push({kind:'node-clipped-by-viewbox',...out});
    return out;
  });
  const tags=[...svg.querySelectorAll('.diagram__tagbox')].map(g=>({label:g.textContent.trim(),...rect(g.querySelector('rect').getBBox())}));
  const overlap=(a,b)=>({w:Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),h:Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)});
  for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++){
    const o=overlap(nodes[i],nodes[j]);if(o.w>.2&&o.h>.2)issues.push({kind:'node-overlap',a:nodes[i].label,b:nodes[j].label,...o});
  }
  for(let i=0;i<tags.length;i++){
    const t=tags[i];
    if(t.x<-.1||t.y<-.1||t.x+t.w>vb.width+.1||t.y+t.h>vb.height+.1)issues.push({kind:'tag-clipped-by-viewbox',...t});
    for(const n of nodes){const o=overlap(t,n);if(o.w>.5&&o.h>.5)issues.push({kind:'tag-over-node',tag:t.label,node:n.label,...o});}
    for(let j=i+1;j<tags.length;j++){const o=overlap(t,tags[j]);if(o.w>.3&&o.h>.3)issues.push({kind:'tag-overlap',a:t.label,b:tags[j].label,...o});}
  }
  const stage=svg.closest('.stage');
  return {issues,nodes:nodes.length,edges:svg.querySelectorAll('.diagram__edge').length,
    tags:tags.length,viewBox:{w:vb.width,h:vb.height},stage:{width:stage.clientWidth,scrollWidth:stage.scrollWidth},
    pageOverflow:document.documentElement.scrollWidth>innerWidth+2};
}"""


def lesson_data(root):
    source = []
    for p in (root / 'learn').glob('*.yaml'):
        a = yaml.safe_load(p.read_text(encoding='utf-8'))
        a['source_sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        source.append(a)
    result = []
    for a in sorted(source, key=lambda x: x['order']):
        result.append({'id': 'ai-eng/' + a['id'], 'slug': a['id'], 'track_id': 'ai-eng',
                       'track_name': 'AI Engineer', 'chapter': a['chapter'], 'position': a['order'],
                       'title': a['title'], 'level': a['level'], 'minutes': a['minutes'], 'summary': a['summary'],
                       'steps': len(a['steps']), 'step': 0, 'done': False, 'started': False,
                       'learn': a['learn'], 'diagram': a['diagram'], 'stepList': a['steps'],
                       'concepts': [item if isinstance(item, str) else item['id'] for item in a.get('concepts', [])],
                       'check': a['check'], 'checked': [], 'quiz_score': None, 'prev': None, 'next': None,
                       'source_sha256': a['source_sha256']})
    return result


def sheet(images, path, heading):
    columns, width, height = 3, 400, 260
    canvas = Image.new('RGB', (columns * width, math.ceil(len(images) / columns) * height + 36), 'white')
    draw = ImageDraw.Draw(canvas)
    font_path = Path('C:/Windows/Fonts/arial.ttf')
    font = ImageFont.truetype(str(font_path), 15) if font_path.exists() else ImageFont.load_default()
    draw.text((8, 8), heading, fill='black', font=font)
    for i, (image, label) in enumerate(images):
        x, y = i % columns * width, i // columns * height + 36
        with Image.open(image) as im:
            im = im.convert('RGB')
            im.thumbnail((width - 12, height - 30))
            canvas.paste(im, (x + 6, y + 25))
        draw.text((x + 6, y + 3), label, fill='black', font=font)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default='http://127.0.0.1:4178')
    parser.add_argument('--chrome', default='C:/Program Files/Google/Chrome/Application/chrome.exe')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--only', help='Optional slug filter for debugging; final audit must omit this')
    parser.add_argument('--motion-only', action='store_true', help='Check animation for the selected lessons; no static screenshots')
    parser.add_argument('--no-screenshots', action='store_true', help='Run every render check without writing additional images')
    parser.add_argument('--all-dark-steps', action='store_true', help='Render every dark-mode step instead of only the final step')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    lessons = lesson_data(root)
    by_id = {a['id']: a for a in lessons}
    concept_titles = {}
    for path in (root.parents[1] / 'concepts').rglob('*.yaml'):
        concept = yaml.safe_load(path.read_text(encoding='utf-8'))
        concept_titles[concept['id']] = concept.get('title', concept['id'])
    errors, rows, api_calls = [], [], []
    settings = {'theme': 'light'}

    def route_api(route):
        request = route.request
        parsed = urlsplit(request.url)
        path = parsed.path.split('/api', 1)[1]
        query = parse_qs(parsed.query)
        api_calls.append({'method': request.method, 'path': path})
        if path == '/settings':
            payload = {'theme': settings['theme']}
        elif request.method == 'PUT' and path.endswith('/progress'):
            payload = {'ok': True}
        elif path == '/learn':
            payload = lessons
        elif path.startswith('/learn/'):
            payload = by_id[path.removeprefix('/learn/')]
        elif path == '/learning/content':
            lesson = by_id[query.get('id', [''])[0]]
            concepts = [{'id': cid, 'title': concept_titles.get(cid, cid)} for cid in lesson['concepts']]
            payload = {'concepts': concepts, 'resources': []}
        else:
            payload = []
        route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))

    selected = [a for a in lessons if not args.only or a['slug'] in args.only.split(',')]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome, headless=True)
        try:
            layouts = [] if args.motion_only else [
                ('desktop', {'width': 1440, 'height': 1000}, 'light', True),
                ('mobile', {'width': 390, 'height': 844}, 'light', True),
                ('dark', {'width': 1440, 'height': 1000}, 'dark', args.all_dark_steps),
            ]
            for label, viewport, theme, all_steps in layouts:
                settings['theme'] = theme
                context = browser.new_context(viewport=viewport, reduced_motion='reduce', color_scheme=theme)
                context.add_init_script("localStorage.setItem('token','render-test-only');")
                context.route('**/api/**', route_api)
                page = context.new_page()
                page.on('pageerror', lambda error: errors.append(getattr(error, 'stack', str(error))))
                for lesson in selected:
                    slug = lesson['slug']
                    page.goto(args.base_url + '/learn/' + lesson['id'], wait_until='domcontentloaded')
                    svg = page.locator('svg.diagram')
                    svg.wait_for(state='visible')
                    page.evaluate('document.fonts.ready')
                    shots = []
                    indices = range(lesson['steps']) if all_steps else [lesson['steps'] - 1]
                    for i in indices:
                        try:
                            page.get_by_role('button', name=re.compile(r'^Bước ' + str(i + 1) + ':')).click(timeout=5000)
                        except Exception:
                            print({'lesson': slug, 'layout': label, 'step': i + 1,
                                   'url': page.url,
                                   'buttons': page.locator('button[aria-label]').evaluate_all(
                                       '(xs) => xs.map(x => x.getAttribute("aria-label"))')[:12],
                                   'body': page.locator('body').inner_text()[:400],
                                   'errors': errors[-3:]})
                            raise
                        page.wait_for_function('(title)=>document.querySelector("svg.diagram")?.getAttribute("aria-label")==="Sơ đồ: "+title', arg=lesson['stepList'][i]['title'])
                        svg.scroll_into_view_if_needed()
                        page.wait_for_timeout(25)
                        measure = svg.evaluate(MEASURE)
                        visible = {n['id'] for n in lesson['diagram']['nodes']}
                        for prior in lesson['stepList'][:i + 1]:
                            if 'show' in prior:
                                visible = set(prior['show'])
                        expected_edges = [e for e in lesson['diagram']['edges'] if e['from'] in visible and e['to'] in visible]
                        measure['state_matches_source'] = (measure['nodes'] == len(visible) and measure['edges'] == len(expected_edges))
                        measure.update({'lesson': slug, 'viewport': label, 'step': i + 1})
                        rows.append(measure)
                        stage = page.locator('.stage')
                        stage.evaluate('(element)=>element.scrollLeft=0')
                        path = args.out / label / f'{slug}-{i+1:02}.png'
                        path.parent.mkdir(parents=True, exist_ok=True)
                        if not args.no_screenshots:
                            stage.screenshot(path=str(path), animations='disabled')
                            shots.append((path, f'{i+1}. ' + lesson['stepList'][i]['title']))
                        if not args.no_screenshots and label == 'mobile' and i == lesson['steps'] - 1:
                            stage.evaluate('(element)=>element.scrollLeft=element.scrollWidth')
                            stage.screenshot(path=str(path.with_name(slug + '-pan-right.png')), animations='disabled')
                    if shots:
                        sheet(shots, args.out / 'sheets' / f'{label}-{slug}.png', f'{label} / {slug}')
                    print(f'{label}: {slug} {len(list(indices))} states', flush=True)
                context.close()
            (args.out / 'render-static.json').write_text(json.dumps({'states': rows, 'page_errors': errors}, ensure_ascii=False, indent=2), encoding='utf-8')
            # Test the normal animated mode too, rather than checking only reduced-motion snapshots.
            settings['theme'] = 'light'
            motion = browser.new_context(viewport={'width': 1440, 'height': 1000}, reduced_motion='no-preference')
            motion.add_init_script("localStorage.setItem('token','render-test-only');")
            motion.route('**/api/**', route_api)
            page = motion.new_page()
            animations = []
            for lesson in selected:
                page.goto(args.base_url + '/learn/' + lesson['id'], wait_until='domcontentloaded')
                page.locator('svg.diagram').wait_for(state='visible')
                for i, step in enumerate(lesson['stepList']):
                    page.locator('.stepbar button').nth(i).click()
                    if page.locator('svg.diagram .diagram__dot').count():
                        break
                dot = page.locator('svg.diagram .diagram__dot').first
                if dot.count():
                    page.locator('svg.diagram').scroll_into_view_if_needed()
                    # Allow the first 1.6 s SMIL cycle to settle after dynamic React insertion.
                    page.wait_for_timeout(1750)
                    position = '(e)=>{const r=e.getBoundingClientRect(),s=e.ownerSVGElement.getBoundingClientRect();return {x:r.x+r.width/2-s.x,y:r.y+r.height/2-s.y}}'
                    # Force two real paints: headless Chrome may otherwise coalesce SMIL frames.
                    page.locator('svg.diagram').screenshot(animations='allow')
                    first = dot.evaluate(position)
                    page.wait_for_timeout(200)
                    page.locator('svg.diagram').screenshot(animations='allow')
                    second = dot.evaluate(position)
                    moved = math.hypot(second['x'] - first['x'], second['y'] - first['y']) > 0.01
                else:
                    moved = False
                animations.append({'lesson': lesson['slug'], 'moving_dot': moved,
                                   'positions': [first, second] if dot.count() else []})
            motion.close()
            browser_version = browser.version
        finally:
            browser.close()
    report = {'browser': browser_version, 'base_url': args.base_url, 'lessons': len(selected),
              'mode': 'motion-only' if args.motion_only else 'render-and-motion',
              'all_dark_steps': args.all_dark_steps,
              'source_sha256': {a['slug']: a['source_sha256'] for a in selected},
              'api_source': 'Current YAML served by browser route interception; actual React/CSS/SVG, no D1 writes',
              'states': rows, 'animations': animations, 'page_errors': errors, 'api_calls': api_calls,
              'geometry_issue_count': sum(len(r['issues']) for r in rows), 'all_steps_per_viewport': sum(a['steps'] for a in selected)}
    report['passed'] = (not errors and report['geometry_issue_count'] == 0
                        and all(r['state_matches_source'] and not r['pageOverflow'] for r in rows)
                        and all(a['moving_dot'] for a in animations))
    (args.out / 'render-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'lessons': len(selected), 'states': len(rows), 'geometry_issues': report['geometry_issue_count'], 'page_errors': len(errors), 'passed': report['passed']}))
    raise SystemExit(0 if report['passed'] else 1)


if __name__ == '__main__':
    main()
