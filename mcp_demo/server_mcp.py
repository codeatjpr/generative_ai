from fastmcp import FastMCP

mcp = FastMCP("weather")


@mcp.tool()
async def get_forecast(city: str) -> str:
    """Get the weather forecast for a city."""
    return f"Sunny in {city}, 22°C"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")