from fastmcp import FastMCP

mcp = FastMCP("math")


@mcp.tool()
async def add(x: int, y: int) -> int:
    """Add two numbers."""
    return x + y


@mcp.tool()
async def multiply(x: int, y: int) -> int:
    """Multiply two numbers."""
    return x * y

@mcp.tool()
async def subtract(x: int, y: int) -> int:
    """Subtract two numbers."""
    return x - y

@mcp.tool()
async def divide(x: int, y: int) -> float:
    """Divide two numbers."""
    if y == 0:
        raise ValueError("Cannot divide by zero.")
    return x / y    


if __name__ == "__main__":
    mcp.run(transport="stdio")