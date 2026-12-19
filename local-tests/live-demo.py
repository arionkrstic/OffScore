"""Exercise a disposable copy only. Invoke inside the private GUI QA environment."""
import asyncio, json, os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def verify():
    assert Path.cwd() == Path('/work') and Path('/work/demo.mscz').exists()
    assert set(os.listdir('/sys/class/net') if Path('/sys/class/net').exists() else []) <= {'lo'}
    app = Path(os.environ['APP'])
    async with stdio_client(StdioServerParameters(command=str(app/'mscore-mcp'))) as pipes:
        async with ClientSession(*pipes) as session:
            await session.initialize()
            async def call(name, **args):
                r = await session.call_tool(name, args)
                assert not r.is_error, r.content
                from mcp.types import TextContent
                assert r.content and isinstance(r.content[0], TextContent), r.content
                text = r.content[0].text
                try:
                    data = json.loads(text)
                except ValueError:
                    data = text
                if isinstance(data, dict):
                    assert not data.get('error') and data.get('success', True), data
                print(name, str(data)[:260], flush=True)
                return data
            d = await call('list_musescore_instances')
            assert len(d['instances']) == 1
            entry = d['instances'][0]
            assert entry['name'] == 'demo' and entry['nstaves'] == 4
            await call('select_musescore_instance', instance_id=entry['instance_id'])
            info = await call('get_score_file_info')
            assert '/work/demo.mscz' in str(info), info
            before = await call('get_score',start_measure=1,end_measure=2)
            assert 'QA_LOCAL_108' not in str(before)
            await call('add_label', measure=1, text='QA_LOCAL_108')
            after = await call('get_score',start_measure=1,end_measure=2)
            assert 'QA_LOCAL_108' in str(after), after
            print('PASS: live MCP edit read back from disposable score')

asyncio.run(asyncio.wait_for(verify(), timeout=55))
