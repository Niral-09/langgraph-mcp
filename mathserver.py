from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Math")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers

    Args:
        a (float): The first number
        b (float): The second number

    Returns:
        float: The sum of the two numbers

    """
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract two numbers

    Args:
        a (float): The first number
        b (float): The second number

    Returns:
        float: The difference of the two numbers
    """
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers

    Args:
        a (float): The first number
        b (float): The second number

    Returns:
        float: The product of the two numbers

    """
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide two numbers

    Args:
        a (float): The first number
        b (float): The second number

    Returns:
        float: The quotient of the two numbers

    """
    if b == 0:
        raise ValueError("Cannot divide by zero")

    return a / b


@mcp.tool()
def add_then_multiply(a: float, b: float, c: float) -> float:
    """Adds a and b, then multiplies the result by c.

    Args:
        a (float): The first number
        b (float): The second number
        c (float): The third number

    Returns:
        float: The result of (a + b) * c
    """
    return (a + b) * c


if __name__ == "__main__":
    mcp.run(transport="stdio")
