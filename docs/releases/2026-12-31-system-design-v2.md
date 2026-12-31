# System Design curriculum v2

This release expands the 30 interactive lessons to **80** across 12 ordered chapters. Existing lesson and path IDs remain stable. There are 81 guided path sessions (including a portfolio checkpoint), 595 diagram steps, 242 lesson-check questions, 275 flashcards and 147 mock-exam questions.

| Chapter | Interactive lessons |
| --- | ---: |
| Nền tảng: yêu cầu, máy tính và mạng | 8 |
| Mở rộng hệ thống và hiệu năng | 6 |
| Dữ liệu, lưu trữ và truy vấn | 8 |
| Hệ phân tán: correctness và coordination | 6 |
| API, messaging và tích hợp | 6 |
| Kiến trúc phần mềm và low-level design | 3 |
| Độ tin cậy, hiệu năng và SRE | 7 |
| Bảo mật hệ thống | 3 |
| Cloud, Infrastructure, DevOps và FinOps | 5 |
| Data System Design | 7 |
| AI & LLM System Design | 5 |
| Thiết kế hệ thống hoàn chỉnh | 16 |

## Scope and design

- Preserve all 30 original interactive lesson IDs and the existing path checkpoint/lesson IDs. Reorder chapters and correct wording on quorum, MVCC and specialized databases.
- Add foundations, advanced distributed systems, software design, production engineering, security, Data/AI system design and case studies. Cross-track Data Engineering and AI Engineering links extend existing knowledge rather than copying detailed technology courses.
- Each new interactive lesson contains objectives, an animated progressive diagram, trade-offs, checks and a guided practical deliverable in the path.
- The timed exam keeps 30 questions / 45 minutes while expanding to 12 domains. Old questions and cards are retained; new questions and decks extend coverage.

## Safe publish

The release marker at `content/tracks/sysdesign/release.json` is an explicit scoped-publish request on a push to main. The deploy workflow validates the complete source first and emits only additive System Design SQL (track, decks/cards, interactive lessons, learning path, question bank and referenced concepts). No global deletes, concept pruning or question retirement. An operator may rerun via workflow_dispatch with `seed_sysdesign=true`; do not use the global content seed merely for this change.

`tests/sysdesign-seed-scope.py` verifies scoped/full-seed parity in disposable SQLite, zero row mutations on unchanged replay, preservation of existing learned progress and an unrelated track, and foreign keys. This is not an estimate of Cloudflare billable reads/writes.

The coverage audit measures structure, not instructional quality or mastery; diagrams and experiments should be exercised by learners.
