from mcp.server.fastmcp import FastMCP

mcp = FastMCP("calc")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Складывает два числа"""
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Умножает числа"""
    return a * b

if __name__ == "__main__":
    mcp.run(transport="stdio")