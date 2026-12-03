"""Small real MCP server for transport checks, with synthetic tenant-scoped data."""
import argparse
import json
import os
import site
from pathlib import Path
from typing import Any, Literal

# Optional temporary install directory; normal virtualenv installations need no override.
if os.environ.get('AI_CHECK_DEPS'):
    site.addsitedir(os.environ['AI_CHECK_DEPS'])

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

from reference import Implementation

ROOT = Path(__file__).parent / 'fixtures'
ROWS = json.loads((ROOT / 'b1-rows.json').read_text(encoding='utf-8'))
CORPUS = json.loads((ROOT / 'corpus.json').read_text(encoding='utf-8'))
TENANT = 'A'  # Trusted identity for this synthetic test server, never a tool argument.
IMPL = Implementation()
server = MCPServer('ai-eng-runtime-check', version='1.0-test', log_level='WARNING')


class CountOutput(BaseModel):
    tenant: str
    count: int


class DocumentOutput(BaseModel):
    id: str
    tenant: str
    version: str
    text: str


class QueryOutput(BaseModel):
    status: Literal['success']
    rows: list[list[Any]]


@server.tool(structured_output=True)
def get_ticket_count() -> CountOutput:
    """Count tickets visible to the fixed trusted tenant in this test session."""
    return CountOutput(tenant=TENANT, count=len([r for r in ROWS if r['tenant'] == TENANT]))


@server.tool(structured_output=True)
def read_document(source_id: str) -> DocumentOutput:
    """Read one synthetic policy document, enforcing trusted tenant before returning text."""
    if not IMPL.authorize_tool('read_document', {'source_id': source_id}, TENANT, CORPUS):
        raise ToolError('document_not_available')
    return DocumentOutput.model_validate(next(d for d in CORPUS if d['id'] == source_id and d['tenant'] == TENANT))


@server.tool(structured_output=True)
def query_tickets(sql: str) -> QueryOutput:
    """Execute a bounded, SQLite-authorized read query on synthetic tenant-scoped tickets."""
    output = IMPL.execute_sql(sql, TENANT, ROWS)
    if output['status'] != 'success':
        raise ToolError('query_' + output['status'])
    return QueryOutput.model_validate(output)


@server.resource('schema://tickets')
def ticket_schema() -> str:
    return 'tickets(id,tenant,category,priority,amount,closed_at); one row per ticket; trusted tenant A'


@server.prompt()
def investigate_ticket(ticket_id: str) -> str:
    return f'Use the read-only ticket tools to investigate {ticket_id}; cite permitted policy sources.'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--transport', choices=['stdio', 'streamable-http'], default='stdio')
    parser.add_argument('--port', type=int, default=17881)
    args = parser.parse_args()
    if args.transport == 'stdio':
        server.run('stdio')
    else:
        server.run('streamable-http', host='127.0.0.1', port=args.port)
