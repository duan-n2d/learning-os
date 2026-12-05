# Microsoft Learn and AI Builder URL imports

The default exact-host allowlist now includes `learn.microsoft.com`, `www.aibuilderclub.com`, and `aibuilderclub.com`. The apex AI Builder hostname redirects to www. Operator overrides still replace the defaults. Redirect validation, HTTPS restrictions, private-address checks, extraction limits and manual approval remain enforced.

The import form shows whether the entered hostname is supported before submission. This checks hostname support, not the existence or accessibility of an individual page.

Verification: validate, content:check, typecheck, 32 second-brain test groups, production build and Worker deployment dry run passed in the isolated release checkout. Tests reject deceptive subdomains and suffixes for all three added hosts, and preserve explicit operator overrides.

`tests/knowledge-import-hosts-browser.py` exercised actual local D1, Queue and public HTTPS with the user's two URLs, including the complete Microsoft collection query parameters. All four browser cases passed (390px/light and 1440px/dark for each URL), with no JavaScript errors or horizontal overflow in the rendered preview. AI Builder produced 15,455 characters and Microsoft Learn 2,096 characters. Drafts remained unapproved and unindexed. No LLM calls or production test writes were made. Results are in [the runtime receipt](2026-12-05-import-hosts.json).

The Microsoft URL is a learning-path overview: importing it does not recursively import linked modules or units. AI Builder extraction includes some promotional text inside the page's primary content; users can remove it during draft review. No curriculum content or content IDs change in this release.
