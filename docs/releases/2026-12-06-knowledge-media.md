# Knowledge media hotfix — 2026-12-06

This release is based on the last live application (`c4228af`) and uses the existing D1 schema through migration 0014. It does not seed curriculum, migrate production, re-embed sources or enable the pending graph/content-review features.

## Included

- Public-page extraction preserves up to 24 meaningful image URLs and alt text, including relative URLs and common lazy-loading attributes.
- External images require an explicit click and an authenticated proxy. PNG/JPEG/WebP only; approved HTTPS hosts, redirects, MIME/signatures, transfer time, bytes and dimensions are bounded. No app credentials are forwarded upstream. Images are temporary browser blobs, not D1 storage.
- Raw remote HTML cannot trigger automatic external image loads. Existing bundled illustrations remain supported. Unsupported formats/hosts retain descriptive text.
- Import settings list both page and image hosts. Operator deny rules apply to page and image fetching. The operator controls host additions; this is not a self-service permission.
- Over-limit chat/import attempts stop incrementing D1 quota counters. This does not remove the account-wide daily cap or eliminate writes from accepted requests.
- Tutor instructions distinguish image references from pixels: no OCR or image understanding is claimed.

## Verification and boundaries

Clean release checks: validate/content registry, TypeScript, 32 existing second-brain tests and production build. The dedicated browser test runs against actual local D1 schema 0014 and Queue, imports the original AI Builder article over HTTPS, loads its diagram through the proxy, saves and reopens the source, and checks mobile/light plus desktop/dark. It makes no model calls or production writes.

Semantic AI admission review is **not included in this hotfix**. Its separate implementation blocks pornography, fraud, incitement and actionable harm while considering educational context, but requires migrations 0015/0016 and an independent server-only signing secret. It remains pending the production D1 write-cap reset. Media host restrictions are not semantic image moderation. No vision model, OCR, multi-user isolation or guarantee of image appropriateness is provided here.

Deployment receipt and browser results accompany this report after release. Production verification must remain read-only while the D1 write cap is exhausted.
