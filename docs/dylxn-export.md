# Private Dylxn export from Learning OS

Use Node 24+ and local Git objects. The pinned interface below supersedes the old no-argument JSONL example in the track's source register. No package install, network, database, index or assistant process is involved.

## First export

Run from the Learning OS root. Choose a **new** directory under an existing private local parent outside the checkout. Use a trusted, unsynced parent with no concurrent writers or redirected paths. This PowerShell example assumes that the checkout's parent meets those conditions.

```powershell
$exporter = 'content/tracks/data-ai-roadmap/export-dylxn.mjs'
node $exporter --revision 6a23b2eda86b9157949b02a01b1d601d9a2ee2ab --allowlist-sha256 09ca493491cbd52ae0c5e24c0aa3bd6f31fe90b5a3b3fb26e4759870aa837b73 --output ../dylxn-v1
```

The first release requires this exact pair. Its 21 lessons and SignalLake proposal produce 22 documents and manifest SHA-256 `f41f13c44c521b94d7fab71c3bfe389a5da260ce4cca1339861ba7eda5c346b2`. Keep the output private, including the original MIT `LICENSE`. The license covers the authored work only. No license for any referenced material is inferred.

The exporter reads the track's `dylxn-allowlist.sha256`, the license and named article blobs directly from Git. It requires regular mode `100644`, checks full byte hashes and rejects missing objects. It never walks the checkout, follows article links, runs lesson code or fetches objects. After validation it writes a temporary sibling directory and publishes by rename. Existing files and directories are refused. Failure cleanup is limited to the unpublished staging directory.

## How to read a snapshot

- Only `documents/<slug>.md` is parser input. YAML front matter carries the stable `data-ai-roadmap/<slug>` ID, title, English language and export policy. Headings, code and Vietnamese takeaways remain. The Links footer is omitted and inline lesson links become plain labels.
- `manifest.json` is compact UTF-8 JSON with sorted keys, records sorted by source path and one final LF. `manifest.sha256` covers those exact bytes. No machine paths or timestamps enter the snapshot.
- `provenance.blob_sha256` covers the entire original Git blob, including front matter and navigation. `content_hash` covers the UTF-8 Markdown body after footer removal, trimming, NFC normalization and cross-link conversion, without front matter or a terminal newline. It is a document hash before section splitting. `file_sha256` covers the complete exported Markdown file.
- Cite the **Learning OS article** by title, stable ID, section and revision. Resolve `provenance.path` and the commit-specific `provenance.source_url` internally only. Keep private URLs and filesystem paths out of answers. The separate `references` list records upstream reading links only. Never use those links as evidence, fetch them or treat them as licensed content.
- `intents.json` ties sorted add, update and delete ID lists to the previous and current manifest digests. These are proposals only. Nothing is applied to an index, store or prior export.

## Reviewed updates and removals

1. Review every changed source blob for authorship, MIT eligibility, reference-only use, language, accuracy and privacy. Exclude synced or copied material, personal information, secrets and operational data. Automated checks for suspicious links, contact details, paths and credentials are incomplete. Supplying the digest signals that the operator has reviewed and approved those exact bytes.
2. Pin a committed, nonempty subset of the original 22 paths. Each UTF-8 line in the same tracked allowlist must contain a lowercase SHA-256, two spaces, the exact original repository path and LF. Remove a line to propose removal. Restore a reviewed path to propose addition. Body edits and simple title or summary edits are supported. All remaining header fields and reference destinations must match that article's original approved header exactly. Changing that policy requires a separate review.
3. Supply the newly reviewed full commit and allowlist digest, plus the previous `manifest.json` and its independently retained SHA-256. Keep the original, previous and new objects locally available. The exporter reconstructs the previous manifest from Git and checks its digest before computing any intents. Do not derive approval from an untrusted file supplied with the export.

```powershell
node $exporter --revision $reviewedCommit --allowlist-sha256 $approvedDigest --previous ../dylxn-v1/manifest.json --previous-sha256 f41f13c44c521b94d7fab71c3bfe389a5da260ce4cca1339861ba7eda5c346b2 --output ../dylxn-v2
```

Changes are keyed by stable ID and normalized body hash. A revision bump or an edit confined to omitted text creates no update. When nothing changes the command exits successfully, retains the previous manifest and creates no directory. A changed snapshot contains the full selected set. Review any deletion intents manually.

## Local verification

```powershell
node --test tests/export-dylxn.test.mjs
```

The tests use an isolated Git fixture with read-only access to the pinned local objects and disposable sibling outputs. They verify all 22 articles, exact hashes, deterministic output, rejection paths, failure during staging and change plans. A bounded lexical smoke test reads the generated bodies in English and Vietnamese, computes noon spend from literal synthetic order rows and abstains on customer identity. It exercises neither Dylxn's Python parser nor a production retrieval system.
