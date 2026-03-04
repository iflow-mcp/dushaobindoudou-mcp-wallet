import asyncio
import json
import sys

async def test_mcp():
    proc = await asyncio.create_subprocess_exec(
        'node', 'dist/mcp-cli.js',
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env={'MCP_ADDRESS': '0x742d35Cc6634C0532925a3b844Bc454e4438f44e'}
    )
    
    # 发送初始化请求
    init_request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}) + '\n'
    proc.stdin.write(init_request.encode())
    await proc.stdin.drain()
    
    # 读取响应
    responses = []
    while True:
        line = await proc.stdout.readline()
        if not line:
            break
        line_str = line.decode().strip()
        if line_str.startswith('{'):
            try:
                resp = json.loads(line_str)
                responses.append(resp)
                if 'result' in resp and 'tools' in resp.get('result', {}):
                    break
            except:
                pass
    
    # 统计工具数量
    for resp in responses:
        if 'result' in resp and 'tools' in resp.get('result', {}):
            tools = resp['result']['tools']
            print(f"✅ 找到 {len(tools)} 个工具")
            for tool in tools:
                print(f"  - {tool.get('name')}: {tool.get('description')}")
            return True
    
    print("❌ 未找到工具列表")
    return False

asyncio.run(test_mcp())
