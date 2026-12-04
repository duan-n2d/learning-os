# AI application prerequisites

Sixteen library articles now teach the prerequisites needed by the existing Python LLM application material. Three are new articles: HTTP failures and bounded polling, CSV/JSON data contracts, and intuitive attention. Thirteen existing articles gain worked examples for strict schemas, retrieval metrics, SQL NULL and join grain, consent and restore gates, injection boundaries, tool cancellation, MCP, tracing, evaluation and cost.

The bounded release contains these articles, a source-hash manifest, seven native execution receipts, the Excel consumer receipt, and a release regression check. Existing card, question, lesson, learn and concept source files remain identical to base `6a3a700d46229b1988dbdc8a8b2cf5f847ffd917`. Existing article IDs are retained; three article IDs are added. Pending migrations, question/card replacements, optional graph work and QA image collections are excluded. The AI track remains under review and is not certified duplicate-free or complete.

The seven completed review batches executed 31 displayed Python blocks and checked 96 article presentations. Native receipts retain the tested versions and limits: local HTTP fault injection; Pydantic contracts; exact retrieval arithmetic; real SQLite queries; browser DOM boundaries and an actual Excel CSV/XLSX consumer; two MCP stdio servers and a loopback HTTP server; and OpenTelemetry SDK exports. Toy vectors are not real embedding quality tests. Cancellation does not prove external rollback, and tracing fixtures do not benchmark provider latency. The consent example does not assess legal compliance. No live model calls were needed.

Before publication, the isolated release passed `npm run validate`, `npm run content:check`, `npm run typecheck`, `npm run build`, question retirement tests and performance correctness tests. The release-specific check compares all existing seed files against the base and renders the 16 exact articles in the real Library UI across three viewports and two themes (96 cases):

```sh
python tests/ai-prerequisites-release.py
python tests/ai-prerequisites-release.py --url http://127.0.0.1:4194 --output /tmp/ai-library-render.json
```

Browser mode requires PyYAML, Playwright and Chromium. `CHROME_PATH` optionally selects a browser. Its API fixtures send no learner or AI writes. This checks headings, displayed code, horizontal overflow and code/table scrolling, not physical devices or assistive technology.

Publication uses the existing main-branch workflow, which migrates, seeds the committed source and deploys. A fresh private D1 export and before/after seed identity comparison accompany publication. Database exports, credentials and screenshots are kept outside Git. The native receipt flags describe those earlier review runs; they are not deployment receipts.

Included source and receipt hashes normalize CRLF to LF so they match Git blobs across platforms. Historical original-byte receipt hashes are retained separately. The release check verifies the included native and render receipts as well as article source.
