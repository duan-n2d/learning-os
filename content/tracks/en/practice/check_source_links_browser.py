"""Check unresolved public URLs in a fresh browser; preserve direct-GET evidence."""
from datetime import datetime, timezone
from pathlib import Path
import argparse, json, re
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--disable-http2', action='store_true', help='Retry transport errors using HTTP/1;does not bypass access challenges')
    args = parser.parse_args()
    previous = json.loads(args.input.read_text(encoding='utf-8-sig'))
    rows = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True,
            args=['--disable-http2'] if args.disable_http2 else [])
        try:
            context = browser.new_context(accept_downloads=False)
            for old in previous['unconfirmed']:
                page = context.new_page()
                seen = []
                page.on('response', lambda response: seen.append(dict(
                    url=response.url, status=response.status,
                    content_type=response.headers.get('content-type', '')))
                    if response.request.is_navigation_request() and response.request.frame == page.main_frame else None)
                row = dict(url=old['url'], direct_get_status=old['status'],
                           browser_status=None, final_url=None, title=None)
                try:
                    response = page.goto(old['url'], wait_until='domcontentloaded', timeout=12000)
                    if response:
                        row.update(browser_status=response.status, final_url=response.url,
                                   content_type=response.headers.get('content-type', ''))
                    row['title'] = page.title()
                except Exception as error:
                    row['error'] = str(error).split('\n')[0][:300]
                finally:
                    if seen:
                        final = seen[-1]
                        row.update(browser_status=final['status'], final_url=final['url'],
                                   content_type=final['content_type'])
                    row['challenge_title'] = bool(re.search(
                        r'just a moment|access denied|robot|forbidden|captcha', row['title'] or '', re.I))
                    row['http_200'] = row['browser_status'] == 200
                    row['loaded_html_without_challenge_title'] = (
                        row['http_200'] and bool(row['title']) and not row['challenge_title'])
                    page.close()
                rows.append(row)
                print(json.dumps(row, ensure_ascii=False), flush=True)
        finally:
            browser.close()
    report = dict(
        checked_at_utc=datetime.now(timezone.utc).isoformat(),
        scope='Fresh headless Chrome navigation to unresolved public source URLs; no login, no private cookies, no form submission. HTTP/title check only, not validation of all source claims.',
        input=str(args.input), rows=rows, total=len(rows),
        disable_http2=args.disable_http2,
        http_200=sum(r['http_200'] for r in rows),
        unresolved=[r['url'] for r in rows if not r['http_200'] or r['challenge_title']])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
