import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server = StdioServerParameters(command="python", args=["server.py"])

async def main():
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Инструмент:", [t.name for t in tools.tools])

            result_add = await session.call_tool("add", {"a": 2, "b": 3})
            print("Результат:", result_add.content[0].text)


asyncio.run(main())
