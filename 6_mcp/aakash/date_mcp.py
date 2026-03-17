# date_mcp_server.py

from datetime import datetime
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("date-server")


@mcp.tool()
def get_current_date() -> str:
    """
    Returns the current system date in DD-MM-YYYY format.
    """
    return datetime.now().strftime("%d-%m-%Y")


if __name__ == "__main__":
    mcp.run()
