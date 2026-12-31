"""Private stdio pagination fixture for the installed MCP SDK 2.3.0."""
import asyncio
import json
from pathlib import Path
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.shared.exceptions import MCPError

PAGES={None:(['a'],'cursor::1'),'cursor::1':([],'cursor::2'),'cursor::2':(['b'],None)}
calls=0
LOG=Path(__file__).resolve().parent/'runtime-evidence/question-cross-bank-drafts-04/mcp-cursors.jsonl'

async def list_tools(context,params):
    global calls
    cursor=None if params is None else params.cursor
    calls+=1
    with LOG.open('a',encoding='utf-8') as stream:
        stream.write(json.dumps({'cursor':cursor,'ordinal':calls})+'\n')
    if cursor not in PAGES:raise MCPError(code=-32602,message='Unknown fixture cursor')
    names,next_cursor=PAGES[cursor]
    return types.ListToolsResult(tools=[types.Tool(name=n,inputSchema={'type':'object'}) for n in names],
                                 nextCursor=next_cursor,_meta={'cursor_seen':cursor,'request_ordinal':calls})

async def main():
    server=Server('pagination-fixture-only',version='1-local',on_list_tools=list_tools)
    async with stdio_server() as (incoming,outgoing):
        await server.run(incoming,outgoing,server.create_initialization_options())

if __name__=='__main__':asyncio.run(main())
