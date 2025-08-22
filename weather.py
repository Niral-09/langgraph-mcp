from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather")


@mcp.tool()
def get_weather(city: str) -> str:
    """Get the weather for a city
    
    Args:
        city (str): The city to get the weather for

    Returns:
        str: The weather for the city
    """
    return "The weather in " + city + " is sunny."


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
