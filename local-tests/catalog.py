"""Run with the MCP environment's Python. Compare the entire stdio catalogue with a pinned list."""
import asyncio
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def verify():
    path = Path(sys.argv[1]).absolute()
    assert path.is_file(), f'Missing server launcher: {path}'
    expected = Path(__file__).with_name('tools.txt').read_text().splitlines()
    async with stdio_client(StdioServerParameters(command=str(path))) as pipes:
        async with ClientSession(*pipes) as session:
            await session.initialize()
            names = []
            cursor = None
            while True:
                from mcp.types import PaginatedRequestParams
                page = await session.list_tools(params=PaginatedRequestParams(cursor=cursor))
                names.extend(t.name for t in page.tools)
                cursor = page.next_cursor
                if not cursor:
                    break
            assert sorted(names) == expected and len(names) == len(set(names)) == 108
            print(f'PASS: {len(names)} MCP tools via stdio; exact upstream name match')

asyncio.run(asyncio.wait_for(verify(), timeout=60))
