---
title: MCP inputSchema — oneOf phải khớp đúng một nhánh
summary: Đếm nhánh JSON Schema, phân biệt oneOf/anyOf, rồi gọi tool qua client/server MCP stdio có kiểm input tại server.
category: Thực hành
level: intermediate
minutes: 35
order: 52
concepts:
- ai/mcp
- ai/tool-calling
- ai/evaluation
tags:
- b5
- worked-example
---

# Không chọn một nhánh tùy ý khi cả hai đều khớp

Đã học JSON object, required/type, Python dict và quy trình MCP tools/list/tools/call trong [bài MCP](/library/ai-eng/mcp-and-agents-cheatsheet). Bài này thêm phép kết hợp schema; không thay bài runtime validation hoặc quyền. Không cần model/API key hoặc database. Dùng Python trong venv, cài bản đã thử: python -m pip install "mcp==2.3.0" "jsonschema==4.26.0". Đây là bản pin cho lab, không phải khẳng định luôn mới nhất.

Chia hai phiên25 phút: đọc/tính schema, rồi theo client/server. Tổng đọc35 phút nằm trong50 phút focus; thực hành chạy/sửa riêng45–70 phút ước lượng. Lưu ba file dưới cùng một thư mục bài tập, chạy schema_contract.py trước rồi schema_client.py. Client tự khởi chạy server; không mở thêm server bằng tay.

## Một nhánh, ít nhất một nhánh và đúng một nhánh

Tool tra cứu giả nhận ticket_id **hoặc** customer_id, chỉ một cách định danh mỗi request. Parent schema khai báo object, hai property text không rỗng và cấm field lạ. Hai nhánh oneOf chỉ yêu cầu có key tương ứng, không cấm key của nhánh kia.

| Payload | Nhánh ticket | Nhánh customer | oneOf | anyOf nếu chỉ đổi keyword |
|---|---|---|---|---|
| ticket_id=T1 | Khớp | Không | Đạt | Đạt |
| customer_id=C1 | Không | Khớp | Đạt | Đạt |
| Cả hai key, text hợp lệ | Khớp | Khớp | Không đạt | Đạt |
| Object rỗng | Không | Không | Không đạt | Không đạt |

oneOf cần **đúng một** nhánh, không chọn “nhánh đầu tiên khớp”. anyOf cần **ít nhất một**, cho phép cả hai. Đổi keyword làm thay đổi contract, không phải tối ưu tương đương. Parent properties/type/additionalProperties vẫn phải đạt: đếm nhánh required không tự xác nhận giá trị đúng kiểu hoặc không có field lạ.

File schema_contract.py:

```python
from copy import deepcopy
from jsonschema import Draft202012Validator

SCHEMA = {
    '$schema': 'https://json-schema.org/draft/2020-12/schema',
    'type': 'object',
    'properties': {
        'ticket_id': {'type':'string', 'minLength':1},
        'customer_id': {'type':'string', 'minLength':1},
    },
    'additionalProperties': False,
    'oneOf': [
        {'type':'object', 'required':['ticket_id']},
        {'type':'object', 'required':['customer_id']},
    ],
}
Draft202012Validator.check_schema(SCHEMA)
validator = Draft202012Validator(SCHEMA)
ANY_SCHEMA = deepcopy(SCHEMA)
ANY_SCHEMA['anyOf'] = ANY_SCHEMA.pop('oneOf')
any_validator = Draft202012Validator(ANY_SCHEMA)

if __name__ == '__main__':
    both = {'ticket_id':'T1','customer_id':'C1'}
    branch_matches = sum(Draft202012Validator(s).is_valid(both)
                         for s in SCHEMA['oneOf'])
    assert branch_matches == 2
    assert not validator.is_valid(both) and any_validator.is_valid(both)
    assert validator.is_valid({'ticket_id':'T1'})
    assert validator.is_valid({'customer_id':'C1'})
    assert not validator.is_valid({})
    assert not validator.is_valid({'ticket_id':1})
    assert not validator.is_valid({'ticket_id':'T1','extra':True})
    print('two branches: oneOf=false, anyOf=true')
```

Các nhánh có type object rõ để tránh hiểu required là validator của mọi kiểu JSON. Với payload có key nhưng value sai kiểu, nhánh required có thể khớp trong khi parent properties làm toàn schema thất bại. Đọc [JSON Schema combining](https://json-schema.org/understanding-json-schema/reference/combining) và [jsonschema validator](https://python-jsonschema.readthedocs.io/en/stable/validate/). Lab không dùng format hoặc remote $ref; không suy mọi keyword đều được model/provider hoặc SDK khác hỗ trợ giống nhau.

## Server kiểm trước business execution

File schema_server.py dùng low-level SDK để công bố nguyên schema và gọi validator tại server. Tool chỉ trả mode/counter trên dữ liệu giả, không thực sự tra khách/ticket. Business counter chỉ tăng sau input hợp lệ; callback xử lý giao thức vẫn nhận request sai để trả lỗi. Không gọi “handler không nhận request” khi điều ta chứng minh là business logic chưa chạy.

```python
import asyncio
import json
import sys
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.shared.exceptions import MCPError
from schema_contract import SCHEMA, validator

business_calls = 0

async def list_tools(context, params):
    return types.ListToolsResult(tools=[
        types.Tool(name='lookup_fixture', inputSchema=SCHEMA)])

async def call_tool(context, params):
    global business_calls
    if params.name != 'lookup_fixture':
        raise MCPError(code=-32602, message='Unknown fixture tool')
    arguments = params.arguments if params.arguments is not None else {}
    accepted = validator.is_valid(arguments)
    if accepted:
        business_calls += 1
    payload = {'accepted':accepted, 'business_calls':business_calls}
    if accepted:
        payload['mode'] = 'ticket' if 'ticket_id' in arguments else 'customer'
    # Synthetic fixture arguments only; do not log real tool payloads.
    print(json.dumps({'received':arguments, **payload}), file=sys.stderr, flush=True)
    return types.CallToolResult(
        content=[types.TextContent(type='text', text=json.dumps(payload))],
        structured_content=payload, is_error=not accepted)

async def main():
    server = Server('schema-alternatives-fixture', version='1-local',
                    on_list_tools=list_tools, on_call_tool=call_tool)
    async with stdio_server() as (incoming, outgoing):
        await server.run(incoming, outgoing, server.create_initialization_options())

if __name__ == '__main__':
    asyncio.run(main())
```

stdout dành cho MCP, log giả đi stderr. Error result trong fixture chỉ cho biết input bị từ chối; không dựa vào nội dung thông báo lỗi của một library để làm contract. Schema đúng cũng chưa cấp quyền với ticket/customer: endpoint thật còn cần principal/tenant, object policy và giới hạn tài nguyên trước đọc dữ liệu. Đọc [MCP Tools revision2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools): inputSchema là JSON Schema; công bố schema cho client không thay kiểm tại server.

## Client gọi qua stdio thật

File schema_client.py dùng cùng Python interpreter/venv để khởi chạy server bên cạnh nó. Bảy request gồm ba lần hợp lệ và bốn lần sai; request sai phải tới server, bị từ chối và không tăng business counter. Bản pin SDK được ghi để tái hiện; khi đổi SDK, kiểm lại API và protocol_version quan sát được thay vì chỉ sửa expected.

```python
import asyncio
import json
import os
import sys
from pathlib import Path
from mcp import Client, StdioServerParameters
from schema_contract import SCHEMA

async def main():
    server_path = Path(__file__).with_name('schema_server.py')
    client = Client(StdioServerParameters(
        command=sys.executable, args=['-u',str(server_path)],
        env=dict(os.environ, PYTHONIOENCODING='utf-8')))
    cases = [
        ({'ticket_id':'T1'}, True, 1),
        ({'customer_id':'C1'}, True, 2),
        ({'ticket_id':'T1','customer_id':'C1'}, False, 2),
        ({}, False, 2),
        ({'ticket_id':1}, False, 2),
        ({'ticket_id':'T1','extra':True}, False, 2),
        ({'ticket_id':'T2'}, True, 3),
    ]
    rows = []
    async with client:
        tools = await client.list_tools()
        assert len(tools.tools) == 1
        assert tools.tools[0].input_schema == SCHEMA
        protocol = client.protocol_version
        for arguments, accepted, count in cases:
            result = await client.call_tool('lookup_fixture', arguments)
            assert result.is_error == (not accepted)
            assert result.structured_content['accepted'] == accepted
            assert result.structured_content['business_calls'] == count
            rows.append({'arguments':arguments, 'accepted':accepted,
                         'business_calls':count})
    print(json.dumps({'passed':True, 'protocol_version':protocol, 'calls':rows}))

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=30))
```

Native JSON Schema riêng và MCP qua pipe là hai bằng chứng khác nhau. Client/server local không chứng minh HTTP transport/auth, quyền tenant, chất lượng model hoặc provider tool-calling hỗ trợ oneOf. Đọc negotiated protocol trong output; bài tham chiếu revision cố định, không gọi đó là kiểm mọi điều khoản spec hoặc phiên bản mới nhất.

## Bài tự làm

Nộp bảng bốn payload cơ bản cùng số nhánh khớp; thêm wrong-type/field lạ và giữ kiểm parent. Lưu tools/list schema, kết quả bảy calls và stderr server cho thấy bốn request sai đã nhận nhưng counter không tăng. Không gửi ID/PII thật.

Nếu cả hai key vẫn được chấp nhận, kiểm schema quảng bá và schema validator server có cùng oneOf không. Nếu chỉ một key vẫn fail, kiểm type/minLength/field lạ trước khi đổi oneOf thành anyOf. Nếu debug text phá stdio, chuyển log khỏi stdout. Khi kẹt, chạy schema_contract.py trước để tách lỗi schema khỏi lỗi khởi chạy server.
