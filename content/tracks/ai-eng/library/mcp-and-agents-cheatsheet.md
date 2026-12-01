---
title: "Cheatsheet MCP và AI agents"
summary: "Tool calling, vòng lặp agent, bộ nhớ và state, MCP (tools, resources, prompts, transport), multi-agent và an toàn."
category: "Cheatsheet"
level: "intermediate"
minutes: 8
order: 5
concepts: [ai/agents]
tags: ["MCP", "agents", "tool calling", "cheatsheet"]
---

# Cheatsheet MCP và AI agents

## Workflow hay agent?

Anthropic phân biệt trong bài [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents):
- **Workflow**: LLM và tool được điều phối bằng **đường code định sẵn** (chuỗi bước, rẽ nhánh, song song).
- **Agent**: LLM tự quyết định bước tiếp theo và tool nào dùng, lặp cho tới khi xong.

Lời khuyên chung: bắt đầu bằng giải pháp đơn giản nhất (một lần gọi LLM + retrieval), chỉ thêm độ phức tạp khi đo được lợi ích. Agent đổi độ trễ và chi phí lấy tính linh hoạt, hợp với bài toán mở khó định trước các bước.

Các mẫu workflow phổ biến: prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.

## Tool calling (function calling)

1. Bạn mô tả tool cho mô hình: tên, mô tả, JSON schema của tham số.
2. Mô hình quyết định gọi tool và trả về tên tool + tham số có cấu trúc. **Mô hình không tự chạy tool**; code của bạn chạy.
3. Bạn trả kết quả về cho mô hình, nó tiếp tục (gọi thêm tool hoặc trả lời).

Tham khảo: [Claude tool use](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview).

Thiết kế tool tốt ([Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)):
- Mô tả như hướng dẫn cho đồng nghiệp mới: khi nào dùng, tham số nghĩa là gì, ví dụ.
- Ít tool nhưng đúng việc, thay vì bọc nguyên một API.
- Trả về thông tin có nghĩa, ngắn gọn (tên thay vì chỉ ID), phân trang, thông báo lỗi chỉ dẫn được cách sửa.
- Validate tham số ở phía server; không tin dữ liệu từ mô hình.

## Vòng lặp agent

```
while chưa xong và chưa vượt ngân sách:
    quan sát (input + kết quả tool trước)
    mô hình suy luận → chọn hành động (tool call) hoặc trả lời cuối
    chạy tool → ghi kết quả vào lịch sử
```

Bắt buộc có: **điều kiện dừng**, giới hạn số vòng, giới hạn token/chi phí, timeout, xử lý lỗi tool (cho mô hình thấy lỗi để thử lại hoặc đổi hướng), và log từng bước để debug.

## Bộ nhớ và state

| Loại | Ý nghĩa | Cách làm |
|---|---|---|
| Ngắn hạn | Lịch sử hội thoại/các bước trong một phiên | Nằm trong context; cắt bớt hoặc tóm tắt khi dài |
| Dài hạn | Sự kiện/sở thích giữ qua các phiên | Lưu ngoài (DB, vector store), truy xuất khi cần |
| State của tác vụ | Tiến độ, kết quả trung gian | Lưu có cấu trúc (DB, state object), để có thể resume sau lỗi |

Context window hữu hạn và đắt: chỉ đưa vào thứ cần thiết. Dữ liệu người dùng lưu lâu dài cần cùng chuẩn quyền riêng tư với phần còn lại của hệ thống.

## MCP: Model Context Protocol

[MCP](https://modelcontextprotocol.io/docs/getting-started/intro) là chuẩn mở để ứng dụng AI kết nối tới nguồn dữ liệu và công cụ bên ngoài; thay vì mỗi ứng dụng tự viết tích hợp riêng cho mỗi hệ thống, hệ thống chỉ cần có một MCP server.

**Vai trò**
- **Host**: ứng dụng AI mà người dùng dùng (IDE, trợ lý chat).
- **Client**: thành phần trong host giữ kết nối tới một server.
- **Server**: chương trình cung cấp khả năng.

**Ba loại thứ server cung cấp**

| Primitive | Ai kiểm soát | Ví dụ |
|---|---|---|
| **Tools** | Mô hình quyết định gọi | Chạy truy vấn SQL chỉ đọc, tạo ticket |
| **Resources** | Ứng dụng/người dùng chọn đưa vào context | Nội dung file, schema bảng |
| **Prompts** | Người dùng chọn | Mẫu prompt tái sử dụng |

**Giao thức**: tin nhắn dùng JSON-RPC. Theo đặc tả hiện hành, hai transport tiêu chuẩn là **stdio** (host chạy server như tiến trình con, hợp với server chạy cục bộ) và **Streamable HTTP** (server từ xa qua HTTP POST, có thể trả luồng SSE). Đặc tả vẫn đang được sửa đổi giữa các phiên bản (ví dụ cách khởi tạo kết nối và một số tính năng bị đánh dấu deprecated), nên khi xây thật hãy đọc [bản đặc tả mới nhất](https://modelcontextprotocol.io/specification/latest) và dùng SDK chính thức thay vì tự cài đặt giao thức.

**Server dữ liệu qua MCP (ý tưởng cho DE)**: bọc warehouse thành vài tool như `list_tables`, `describe_table`, `run_readonly_query`, kèm semantic layer ([Semantic layer](/library/data-eng/semantic-layer)). Quyền ở phía server: tài khoản chỉ đọc, giới hạn bảng và số dòng, timeout, ghi log mọi truy vấn.

**Bảo mật MCP**
- Chỉ kết nối server tin cậy; mô tả tool và kết quả tool đều có thể chứa chỉ dẫn độc hại (tool poisoning, prompt injection).
- Xác thực và phân quyền cho server từ xa theo hướng dẫn trong đặc tả (OAuth cho HTTP).
- Quyền tối thiểu cho từng tool; xác nhận của người cho hành động ghi.
- Tránh "tam giác chết": một agent vừa đọc dữ liệu riêng tư, vừa đọc nội dung không tin cậy, vừa có khả năng gửi dữ liệu ra ngoài.

## Multi-agent

- Dùng khi tác vụ chia song song được, hoặc cần ngữ cảnh/chuyên môn tách biệt (orchestrator chia việc cho worker).
- Giá phải trả: nhiều token hơn, khó debug, lỗi lan truyền, khó đồng bộ state.
- Với nhiều bài toán, một agent với vài tool tốt là đủ. Đừng thêm agent chỉ vì kiến trúc nghe hấp dẫn.
- Cần: giao thức giao việc rõ (đầu vào/đầu ra có cấu trúc), giới hạn vòng lặp, và trace xuyên suốt các agent.
- Framework: [LangGraph](https://langchain-ai.github.io/langgraph/) biểu diễn agent như đồ thị trạng thái; có thể cũng tự viết vòng lặp đơn giản bằng SDK của nhà cung cấp.

## An toàn agent (tóm tắt)

- Quyền tối thiểu; tách tool đọc và tool ghi; xác nhận người cho hành động không đảo ngược.
- Sandbox cho code do agent sinh ra.
- Giới hạn ngân sách (bước, token, tiền, thời gian).
- Coi nội dung lấy về (web, email, tài liệu) là dữ liệu không đáng tin.
- Ghi log đầy đủ để kiểm toán; thử nghiệm red-team. Xem [LLMOps](/library/ai-eng/llmops-evaluation-guardrails).

## Agent cho việc dữ liệu

Các use case: hỏi đáp qua [text-to-SQL](/library/data-eng/text-to-sql), điều tra chất lượng dữ liệu, tóm tắt lineage, sinh tài liệu schema. Xem [AI agents cho công việc dữ liệu](/library/data-eng/ai-agents-for-data-work).
