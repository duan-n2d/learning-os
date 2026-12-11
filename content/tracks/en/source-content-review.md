# Đối chiếu nội dung nguồn ngoài — 2026-12-04

Đã đọc nội dung qua dịch vụ tra cứu web cho10 trong15 URL trước đây không xác
nhận được bằng GET trực tiếp. Đây là bằng chứng mới về nội dung đọc được,
**không phải10 kết quả GET200 mới**. Không chạy lại/ghi đè lượt GET hay Chrome
cũ; số đo của lượt GET gần nhất vẫn là15/30, còn15 chưa xác nhận HTTP200.

## Phạm vi đã đối chiếu

| Nguồn đọc được | Bài/guide hiện có | Kết luận có giới hạn |
|---|---|---|
| [British Council articles](https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2-grammar/articles-a-an-the) | articles-a-an-the | Core rules determiner/a-an theo âm/generic plural và uncountable phù hợp. Chưa lấy trang này làm kiểm chứng mọi ngoại lệ địa danh/institutional nouns. |
| [Defining relatives](https://learnenglish.britishcouncil.org/free-resources/grammar/b1-b2/relative-clauses-defining-relative-clauses) | relative-clauses, B2 lab | Essential information và object-relative omission phù hợp; trang này không đủ để nghiệm thu mọi non-defining/reduced-clause rule. |
| [Inversion/emphasis](https://learnenglish.britishcouncil.org/free-resources/grammar/c1/emphasis-cleft-sentences-inversion-auxiliaries) | B3 inversion/reporting lab | Fronted negative adverbial và subject-auxiliary inversion phù hợp. Không dùng nó thay nguồn reported speech chưa đọc được. |
| [Present perfect](https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference/present-perfect) | tenses-overview | Form và past-to-present/finished-time distinction phù hợp; không kiểm mọi tense/example hoặc biến since/for thành công tắc chọn thì. |
| [Wellington AWL families](https://www.wgtn.ac.nz/lals/resources/academicwordlist/sublist) | path AWL/en-academic-1 | Trang phân biệt word families và cấu trúc sublists, có PDF families được mở qua link chính trang. Không nhận đây là audit mới từng membership/POS/IPA/sublist tag của cả deck. |
| [British Council delivery comparison](https://takeielts.britishcouncil.org/blog/ielts-on-paper-vs-computer-how-to-choose) | B5 timed portfolio | Phần timing phân biệt computer checking với paper transfer. Trang có update nhưng vẫn giữ header2023/các đoạn paper cũ; không dùng riêng nó để bảo đảm mọi format tại mọi thị trường. Bài local đã yêu cầu đối chiếu lịch trung tâm và thông báo IELTS mới. |
| [Listening practice](https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/academic/listening) | B5 timed portfolio | Đọc được nội dung/tasks/downloads; có bốn phần/40 câu. Không coi trang practice/demo hoặc việc đọc trang là bài nghe timed của người học. |
| [Speaking practice](https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/academic/speaking) | speaking-parts-1-3 | Ba parts/11–14phút và long-turn preparation/speaking windows phù hợp. Không đánh giá fluency/pronunciation hoặc band bằng các quiz chữ. |
| [Plan/map answer-key PDF](https://takeielts.britishcouncil.org/sites/default/files/%5Bdownloads%5D/ielts-listening-computer-delivered-plan-map-diagram-labelling-answer-key.pdf) | B5 official audio exercise | Đọc được đúng PDF/task với ba answer entries; không chép key vào teaching source hoặc tính người học đã đạt. |
| [Plan/map transcript PDF](https://takeielts.britishcouncil.org/sites/default/files/%5Bdownloads%5D/ielts-listening-computer-delivered-plan-map-diagram-labelling-transcript.pdf) | B5 official audio exercise | Nội dung hướng dẫn đường đi đọc được, không phải challenge page. Không phát lại media, không thay audio-decoding receipt64.13giây cũ bằng việc đọc PDF. |

Các ví dụ/bài mẫu local vẫn là nội dung gốc, không sao chép transcript, sample
test hoặc đoạn dài của các nguồn này. Không lưu toàn văn PDF vào repository.

## Còn chưa đọc được trong lượt này

Cả5 trang Cambridge conditionals-if, passive-forms, phrasal-verbs-and-multi-word-verbs,
reported-speech-indirect-speech và when vẫn không đọc được qua dịch vụ web.
GET cũ trả403 không chứng minh trang chết. Không tự thay URL hoặc gán nội dung
nguồn chưa xem thành đã xác minh. Danh sách URL đầy đủ và giới hạn từng trang
ở [observations](source-content-observations.json).

## Bằng chứng và phần còn mở

[Recorder](practice/record_web_source_review.py) chỉ đọc teaching source để lưu
hash và562 card IDs/295 question IDs trước/sau thao tác ghi báo cáo; không đổi
bài giảng/deck/question/path. So sánh này là baseline đầu lô hiện tại, không thay
manifest giữ ID gốc và một Reading migration đã duyệt ở các lô trước.
[Evidence](practice/runtime-evidence/2026-12-04-web-source-review/content-review.json),
[source/ID audit](practice/runtime-evidence/2026-12-04-web-source-review/source-id-audit.json).

Writing `s_f842602ff68d6580` và đề thay `s_b83d033683a3e736` vẫn nguyên trạng
chờ duyệt; chưa áp dụng/seed/deploy. Nguồn ngoài đọc được thêm không đóng ngoại
lệ Writing, không chứng minh duplicate-free hoặc nghiệm thu toàn EN.


## Update 2026-12-06: Cambridge search-index excerpts

On this date, the web search index exposed text excerpts for all five official Cambridge URLs below. Direct GET remains HTTP 403, and direct page opening still fails. The excerpts support only the listed claims; they do not constitute full-page retrieval or a complete audit. Detailed evidence: [search-index review JSON](practice/runtime-evidence/2026-12-06-cambridge-search-review.json).

- [Conditionals: if](https://dictionary.cambridge.org/grammar/british-grammar/conditionals-if): common conditional patterns, mixed conditionals, usual modal placement, and contextual exceptions with will/would. This supports the local article's core and its explicit exception note; it does not check every locally written example.
- [Passive: forms](https://dictionary.cambridge.org/grammar/british-grammar/passive-forms): passive be + past participle, including modal + be + past participle. This supports the local correction `will be sent`; it does not check every passive claim.
- [Phrasal verbs and multi-word verbs](https://dictionary.cambridge.org/grammar/british-grammar/phrasal-verbs-and-multi-word-verbs): categories of multi-word verbs and pronoun placement with separable phrasal verbs. This supports `hand it in`. The grammar-page extract does not establish the `look into` contrast; Cambridge's [learner-dictionary entry](https://dictionary.cambridge.org/dictionary/english/look-into) lists `look into something` as a phrasal verb and gives `look into it` as an example, supporting the local form without a full syntactic analysis.
- [Reported speech: indirect speech](https://dictionary.cambridge.org/grammar/british-grammar/reported-speech-indirect-speech): statement/question/command clause patterns, if/whether for yes-no questions, and context-sensitive backshift. This supports selected local patterns; not every authored example was checked.
- [When](https://dictionary.cambridge.org/grammar/british-grammar/when): future temporal clauses use present forms, and `when` as a question word is distinct from a temporal conjunction. This supports the lesson's distinction; it does not validate the complete tenses overview.

## Follow-up official Cambridge indexed-content check — 2026-12-06

A fresh official-domain search returned substantially expanded indexed text for all five pages. I compared those excerpts with the current local examples in `conditionals.md`, `conditionals-in-context-and-practice.md`, `passive-voice.md`, `b2-sentence-choice-lab.md`, `b3-reported-speech-lab.md`, and `tenses-in-context-and-practice.md`. The supported points remain consistent: ordinary future conditionals normally keep the modal result in the main clause, while Cambridge also documents context-sensitive `will/would` in an if-clause; passive forms use the appropriate form of `be` plus the past participle; a pronoun object precedes the particle of a separable phrasal verb; reported clause form depends on statement/question/command, with statement word order in indirect questions and context-dependent backshift; and future temporal `when` clauses use present forms while indirect questions can retain `will`.

This review found no factual correction to apply to those examples. Direct page opening still failed in the browsing tool, and the latest direct GET evidence remains 403 for the five Cambridge URLs. Indexed excerpts support only the claims listed above; they do not prove every authored example or amount to a full-page audit. Machine-readable record: [`2026-12-06-cambridge-search-followup.json`](practice/runtime-evidence/2026-12-06-cambridge-search-followup.json).

The same follow-up checked Wellington's official indexed AWL page and PDF. They support the deck's description of 570 word families, sublists ordered by frequency (60 families each except the final 30), and family-level membership including spelling variants. The existing B4 mapping receipt records 32 AWL families and keeps seven academic extensions outside the AWL label; the indexed headword and family-list examples agree with that approach. Direct GET still returned 403 for the page and PDF in this environment, so this does not resolve the transport/access status or re-verify every mapped card. No vocabulary card or label was changed.

The preceding section “Còn chưa đọc được trong lượt này” records the 2026-12-04 retrieval state. The 2026-12-06 result changes content access through search-index excerpts only; it does not change direct GET status or prove every claim in EN. Writing was approved and applied on 2026-12-05; see [the review and render record](approved-writing-table-review.md). No seed/deploy.
