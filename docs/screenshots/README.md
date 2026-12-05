# README screenshots

These are captures of the actual built React UI on 2026-12-05, replacing the old SVG overview in both READMEs. They use deterministic API fixtures: counts/progress are illustrative, the lesson comes from committed content and the chat is explicitly labeled a demo. They contain no production learner records, real credentials or live model responses.

| Asset | View | Theme |
|---|---|---|
| today-desktop.png | Today, 1440×1000 | Light |
| today-mobile.png | Today, 390×844 | Light |
| lesson-desktop.png | Step-by-step RAG lesson, 1440×1000 | Dark |
| chat-desktop.png | Illustrative chat, 1440×1000 | Light |

To reproduce, install Python Playwright/PyYAML and a supported Chromium browser, then run from the project root:

```sh
npm ci
npm run build
npm exec vite preview -- --host 127.0.0.1 --port 4201
# In another terminal:
python scripts/capture-readme-screenshots.py --url http://127.0.0.1:4201
```

The script uses installed Chrome when available; `CHROME_PATH` can select another executable. Otherwise it uses Playwright's Chromium. Every API request is intercepted; automatic lesson-progress requests receive fixture responses. No real Worker/D1 or AI calls are made. The script checks for page errors and horizontal page overflow before saving the four viewport captures.

[capture.json](capture.json) records the source revision, source/image/helper SHA-256 hashes, viewport/theme settings, browser version and intercepted request paths. Regenerating assets intentionally updates this metadata. Captures show actual rendering, not a full accessibility or all-control interaction audit. Track runtime QA images are maintained separately under their practice directories.

The unused `learning-os-overview.svg` is retained as an earlier illustration; it is no longer the README preview.
