from contextlib import asynccontextmanager

from fastmcp import FastMCP

from tripit_mcp.client import TripItClient
from tripit_mcp.tools.helpers import register_helper_tools
from tripit_mcp.tools.read import register_read_tools
from tripit_mcp.tools.write import register_write_tools


def create_server(mode: str, credentials: dict) -> FastMCP:
    client = TripItClient(credentials)

    @asynccontextmanager
    async def lifespan(server):
        try:
            yield {"client": client}
        finally:
            await client.close()

    mcp = FastMCP(
        "TripIt",
        description="Access and manage TripIt travel data",
        lifespan=lifespan,
    )

    register_read_tools(mcp, client)
    register_helper_tools(mcp, client)
    if mode == "read-write":
        register_write_tools(mcp, client)

    return mcp
