---
title: "Cheatsheet MCP và AI agents"
summary: "Tool calling, vòng lặp agent, bộ nhớ và state, MCP (tools, resources, prompts, transport), multi-agent và an toàn."
category: "Cheatsheet"
level: "intermediate"
minutes: 60
order: 5
concepts: [ai/agents]
tags: ["MCP", "agents", "tool calling", "cheatsheet"]
---

# Cheatsheet MCP và AI agents

Đọc theo ba lượt khoảng20 phút: kiến trúc/contract; chạy stdio; pagination và notification. Phần pagination có thêm20–35 phút thực hành ngoài60 phút đọc. Chạy từng cặp file trong thư mục bài tập riêng, không ghép server Count và server pagination thành một process.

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

State tác vụ có version được lưu bền ngoài context; memory không cấp quyền. Xem [workflow và phục hồi](/library/ai-eng/workflow-recovery).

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

## Ba file nhỏ để kiểm MCP thật và hợp đồng kết quả

Ví dụ dưới được thiết kế cho Python SDK `mcp==2.3.0`; dùng môi trường thực hành riêng, cài SDK rồi ghi version Pydantic/SDK và protocol thực tế. Mục tiêu là hợp đồng bền, không học sâu framework. API SDK hoặc protocol phiên bản khác có thể cần đổi cách khởi tạo; không ghép mã của nhiều phiên bản mà không kiểm. Tất cả dữ liệu là số đếm giả, không nối database hay model.

Đầu tiên lưu `mcp_contract.py`. Contract riêng của tool demo yêu cầu đúng một text block chứa JSON bằng structuredContent. Điều này không có nghĩa mọi text content trong MCP đều phải là JSON. outputSchema mô tả structuredContent; `isError=false` không thay validation hoặc invariant giữa hai biểu diễn. Bài này dùng Count chung cho server và client để không sao chép định nghĩa schema ở nhiều nơi.

```python
import json
from pydantic import BaseModel, ConfigDict

class Count(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    count: int

def check_result(result):
    if result.get('isError', False):
        raise ValueError('tool_error')
    structured = Count.model_validate(result['structuredContent']).model_dump()
    text_blocks = [block['text'] for block in result['content'] if block['type'] == 'text']
    if len(text_blocks) != 1:
        raise ValueError('text_contract')
    text_value = Count.model_validate(json.loads(text_blocks[0])).model_dump()
    if text_value != structured:
        raise ValueError('representations_disagree')
    return structured
```

Sau đó lưu `mcp_count_server.py` cùng thư mục. Server trả count=3 của fixture, không đếm ticket thật. Không print vào stdout khi dùng stdio vì đó là kênh protocol; log chẩn đoán cần đi stderr theo cách SDK hỗ trợ.

```python
from mcp.server import MCPServer
from mcp_contract import Count

server = MCPServer('demo-docs', version='1.0-demo', log_level='WARNING')

@server.tool(structured_output=True)
def count_tickets() -> Count:
    """Return the fixed count of the synthetic teaching fixture."""
    return Count(count=3)

if __name__ == '__main__':
    server.run('stdio')
```

Cuối cùng lưu `mcp_count_client.py`, chạy `python mcp_count_client.py`. Client mở hai tiến trình server từ cùng file và đóng chúng khi thoát context. Không tự chạy thêm hai server trong terminal. `configured-A/B` là identity cấu hình do host của bài tự đặt, không lấy từ text model hoặc tên hiển thị server.

```python
import asyncio
import json
import sys
from pathlib import Path
from mcp import Client, StdioServerParameters
from mcp_contract import check_result

async def main():
    server_file = Path(__file__).with_name('mcp_count_server.py')
    params = StdioServerParameters(command=sys.executable, args=['-u', str(server_file)])
    catalog, counts, protocols, names = [], [], [], []
    async with Client(params) as first, Client(params) as second:
        for connection_id, client in [('configured-A', first), ('configured-B', second)]:
            listing = await client.list_tools()
            tool = next(tool for tool in listing.tools if tool.name == 'count_tickets')
            if tool.output_schema is None:
                raise ValueError('missing_output_schema')
            result = await client.call_tool('count_tickets', {})
            counts.append(check_result(result.model_dump(by_alias=True)))
            catalog.append((connection_id, tool.name))
            protocols.append(client.protocol_version)
            names.append(client.server_info.name)
    assert counts == [{'count': 3}, {'count': 3}]
    assert len(set(catalog)) == 2
    assert len({tool_name for _, tool_name in catalog}) == 1
    assert names == ['demo-docs', 'demo-docs']
    print(json.dumps({'catalog': catalog, 'counts': counts,
                      'protocols': protocols, 'display_names': names}))

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=20))
```

Kết quả đúng: hai count=3, hai khóa catalog khác nhau nhưng cùng tool name và display name. Chọn tool bằng cặp identity kết nối + tool name trong ví dụ host; dùng riêng `count_tickets` hoặc `demo-docs` sẽ làm mất phân biệt. Trong sản phẩm thật, identity phải gắn cấu hình/đích xác thực và lifecycle kết nối đáng tin; namespace không tự cấp authorization hoặc làm server đáng tin.

Tự kiểm contract: cho structuredContent count=3 nhưng text JSON count=4 phải lỗi `representations_disagree`; chuỗi `"3"` thay số nguyên hoặc thiếu count phải bị từ chối theo schema. Trả text giải thích tự do có thể hợp lệ với một MCP tool khác, nhưng không khớp contract demo này. Nếu có nhiều text block/image/resource thì phải thiết kế cách dùng theo tool, không chọn bừa phần tử đầu tiên. Contract trên là kiểm hẹp trên object từ SDK, chưa phải validator mọi response không tin cậy.

Các khái niệm tên tool/outputSchema đối chiếu [Tools, protocol2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Chỉ dùng thông tin client/server/version thực sự ghi được để báo tương thích; chạy hai server local chưa chứng minh HTTP OAuth, remote identity hoặc mọi host đều dùng cùng kiểu khóa catalog.

## Notification không có JSON-RPC response, kể cả khi lỗi

JSON-RPC2.0 phân biệt message không có member id với request có id. Hai frame dưới chỉ minh họa JSON-RPC, chưa phải request MCP hoàn chỉnh: MCP còn có method, metadata/header và lifecycle theo phiên bản. Method trong ví dụ cũng không được mặc định server nào đều hỗ trợ.

```json
{"jsonrpc":"2.0","method":"notifications/demo","params":{"note":"synthetic"}}
```

```json
{"jsonrpc":"2.0","id":"request-demo","method":"demo/check","params":{}}
```

Notification ở frame đầu không nhận JSON-RPC result/error response, dù method không được hỗ trợ. Sự im lặng không chứng minh nghiệp vụ thành công. Nếu cần acknowledgement, chọn request/method được hỗ trợ có hợp đồng phản hồi, theo dõi response/timeout; không chỉ gắn id vào một tên notification MCP rồi cho rằng đã có method request hợp lệ. `id:null` vẫn là có member id, không phải cùng loại với bỏ id; tránh dùng null làm ID request theo khuyến nghị JSON-RPC.

HTTP có status riêng: ví dụ nhận notification có thể trả202 với body rỗng; đó không phải result nghiệp vụ và không chứng minh thao tác đã thực hiện. Với protocol2026-07-28, request MCP còn có metadata bắt buộc theo spec; SDK đảm nhiệm nhiều chi tiết đó. Không tự gửi frame minh họa thiếu metadata vào server rồi dùng lỗi transport để kết luận JSON-RPC sai. Đối chiếu [JSON-RPC notification](https://www.jsonrpc.org/specification#notification).

Hủy cũng có hợp đồng riêng: theo [cancellation protocol2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation), cách báo hủy phụ thuộc transport. Không suy local `Task.cancel()` tự chứng minh server ngoài hệ đã dừng hoặc rollback. Bài [vòng tool và hủy có thể kiểm](/library/ai-eng/tool-loop-worked-example) tách rõ request/cleanup/terminal/side effect.

## Pagination: trang rỗng chưa chắc đã hết catalog

Một lần tools/list có thể chỉ là một trang. Theo [mô hình pagination của MCP](https://modelcontextprotocol.io/specification/2025-06-18/server/utilities/pagination), cursor là token opaque do server cấp; client không tự tăng số trang, đoán page size hoặc sửa chuỗi token. Trong contract fixture dưới, chỉ thiếu nextCursor mới kết thúc; trang rỗng nhưng có nextCursor vẫn cần đi tiếp. Giữ page budget/deadline và phát hiện cursor lặp để tránh loop vô hạn trên server lỗi.

Hai file sau đã kiểm với SDK mcp2.3.0 trên Python3.14.6, thương lượng protocol2026-07-28. API lớp/hàm SDK có thể đổi theo phiên bản; ví dụ không tuyên bố kiểm conformance toàn bộ một bản đặc tả. Phần cài interpreter/dependency và cách giữ version dùng lại từ cặp Count ở trên; không cần framework agent. Lưu file server đầu tiên dưới tên `mcp_page_server.py`:

```python
import asyncio
import json
import sys
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.shared.exceptions import MCPError

PAGES = {None: (['read_alpha'], 'opaque-A'),
         'opaque-A': ([], 'opaque-B'),
         'opaque-B': (['read_beta'], None)}

async def list_tools(context, params):
    cursor = None if params is None else params.cursor
    print(json.dumps({'fixture_cursor': cursor}), file=sys.stderr, flush=True)
    if cursor not in PAGES:
        raise MCPError(code=-32602, message='Unknown fixture cursor')
    names, next_cursor = PAGES[cursor]
    tools = [types.Tool(name=name, inputSchema={'type': 'object'}) for name in names]
    return types.ListToolsResult(tools=tools, nextCursor=next_cursor)

async def main():
    server = Server('page-demo-only', version='1-local', on_list_tools=list_tools)
    async with stdio_server() as (incoming, outgoing):
        await server.run(incoming, outgoing, server.create_initialization_options())

if __name__ == '__main__':
    asyncio.run(main())
```

Server chỉ quảng bá hai tool giả để kiểm catalog, chưa thực thi tool và chưa có OAuth/authorization. Các token giả được ghi stderr để nhìn request thật, không ghi debug vào stdout của stdio. Token pagination thật có thể chứa thông tin nhạy cảm; không bê cách log nguyên token này vào production. Không mang cursor sang phiên khác hoặc coi nó là credential cấp quyền.

File thứ hai `mcp_page_client.py` dùng đúng interpreter đã có SDK để chạy server con. Gọi refresh trong SDK đã kiểm để fixture thực sự gửi request, không suy từ một cache hit rằng server đã thấy cursor:

```python
import asyncio
import json
from pathlib import Path
import sys
from mcp import Client, StdioServerParameters

async def collect_tools(fetch, max_pages=8):
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError('positive_integer_page_budget_required')
    cursor, seen, requests, names = None, {None}, [], []
    for _ in range(max_pages):
        requests.append(cursor)
        page = await fetch(cursor)
        names.extend(tool.name for tool in page.tools)
        cursor = page.next_cursor
        if cursor is None:
            return {'requests': requests, 'tools': names}
        if not isinstance(cursor, str):
            raise ValueError('cursor_must_be_string')
        if cursor in seen:
            raise ValueError('cursor_cycle')
        seen.add(cursor)
    raise ValueError('page_budget_exhausted')

async def main():
    server = Path(__file__).with_name('mcp_page_server.py')
    params = StdioServerParameters(command=sys.executable, args=['-u', str(server)])
    async with Client(params) as client:
        async def fetch(cursor):
            return await client.list_tools(cursor=cursor, cache_mode='refresh')
        result = await collect_tools(fetch)
        assert result['requests'] == [None, 'opaque-A', 'opaque-B']
        assert result['tools'] == ['read_alpha', 'read_beta']
        result['protocol'] = client.protocol_version
    print(json.dumps(result))

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=20))
```

Chạy `python mcp_page_client.py`: stdout client phải báo hai tên tool và ba cursor request; stderr server xác nhận None/opaque-A/opaque-B. Nếu dừng ngay khi trang giữa rỗng, chỉ thu read_alpha và bỏ mất read_beta. Nếu sửa token bằng cách tự tăng suffix, server phải trả invalid params, không tự hiểu đó là trang hợp lệ. Không dùng số item ít hơn một giá trị đoán trước làm điều kiện dừng.

Tự kiểm bằng fetch fixture local: chỉ một trang không continuation; trang rỗng cuối; cursor lặp; hết max_pages; token là chuỗi rỗng. Hàm coi chuỗi rỗng là một token opaque nếu contract cho phép, khác None kết thúc; đây không phải tuyên bố mọi server nhận mọi string. App thật còn cần policy khi catalog thay đổi giữa các trang, tool ID trùng, lỗi/timeout và quyền đổi trong phiên. Các vấn đề đó chưa được chứng minh bằng ba trang ổn định này. Page budget không thay timeout mỗi request; outer wait_for chỉ là deadline của bài tập local.

## Multi-agent

Chỉ giới thiệu giới hạn và khi nào cần phân công. Không yêu cầu dựng multi-agent để qua bậc; so workflow/một agent trước. Xem [workflow và phục hồi](/library/ai-eng/workflow-recovery).

## An toàn agent (tóm tắt)

An toàn là chapter riêng bắt buộc B4. Xem [prompt injection](/library/ai-eng/injection-boundaries) và [PII, quyền sử dụng, bias](/library/ai-eng/pii-rights-bias).

## Agent cho việc dữ liệu

Các use case: hỏi đáp qua [text-to-SQL](/library/data-eng/text-to-sql), điều tra chất lượng dữ liệu, tóm tắt lineage, sinh tài liệu schema. Xem [AI agents cho công việc dữ liệu](/library/data-eng/ai-agents-for-data-work).


## Thực hành có lời giải

Đọc [vòng tool Python và timeline checkpoint](/library/ai-eng/tool-loop-worked-example) rồi lưu đầu vào, kết quả và giới hạn của bài làm riêng.

## Khi nào KHÔNG nên dùng

Không dùng agent hoặc MCP khi một hàm Python/workflow cố định đáp ứng đủ. Graph/Cypher là tùy chọn; thông tin phiên bản giao thức cần kiểm ở tài liệu chính thức lúc thực hành.
