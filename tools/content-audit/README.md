# Rust content audit

Read-only companion to the existing Node validators. It never seeds, changes IDs,
rewrites content, or connects to D1. Run from the `learning-os` directory.

Requirements: a stable Rust toolchain with Cargo. On Windows, the usual MSVC
toolchain also requires Visual Studio C++ build tools and the Windows SDK.

```sh
npm run content:audit:rust
npm run content:audit:rust -- --track ai-eng --check
cargo test --locked --manifest-path tools/content-audit/Cargo.toml
```

The first command builds the release executable. Later, invoke
`tools/content-audit/target/release/content-audit` directly (`.exe` on Windows) to
avoid Cargo startup. For another working directory, pass `--root PROJECT`.
`Cargo.lock` fixes the tested dependency versions.

Output is JSON containing per-track counts, normalized duplicate front/stem
groups, and errors. Normalization applies Unicode NFKC, lowercase, and collapsed
whitespace **within each track**. Accents remain significant. Repeated question
stems are a review signal: different options/answers can make them distinct
questions. There is no automatic merge or deletion.

Checks include YAML parsing for decks/questions/learn/path, Markdown frontmatter,
declared concept references, and `/library/TRACK/SLUG`, `/learn/TRACK/SLUG`,
`/concepts/NAMESPACE/SLUG` destinations in Markdown links and YAML strings.
Query strings/fragments are stripped before checking the destination file.
This is not a full Markdown parser: fenced examples may also produce findings;
fragment anchors, external URLs, other application routes, semantic similarity,
and teaching quality are outside its scope. The CLI makes no network requests.

Exit codes: `0` for a successful report, `1` for errors (or duplicate groups when
`--check` is present), `2` for invalid arguments/root. Even without `--check`,
parse/reference errors fail. Keep `npm run validate` and `npm run content:check`;
they perform additional schema, seed, and registry checks.

The initial Windows verification used Rust 1.100.1 GNU with the bundled linker:

```powershell
$env:RUSTFLAGS='-C linker=rust-lld -C link-self-contained=yes'
cargo +stable-x86_64-pc-windows-gnu test --locked --manifest-path tools/content-audit/Cargo.toml
cargo +stable-x86_64-pc-windows-gnu build --release --locked --manifest-path tools/content-audit/Cargo.toml
```

The temporary toolchain used during verification lives outside the repository;
install your own toolchain for continued development. No app dependencies or
runtime deployment language changed.
