import click

from tripit_mcp.oauth import load_credentials, run_oauth_setup
from tripit_mcp.server import create_server


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """TripIt MCP Server — access and manage TripIt travel data."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(serve)


@cli.command()
@click.option(
    "--mode",
    type=click.Choice(["read-only", "read-write"]),
    default="read-only",
    help="Server mode.",
)
@click.option(
    "--transport",
    type=click.Choice(["stdio", "sse", "streamable-http"]),
    default="stdio",
    help="Transport protocol.",
)
@click.option("--host", default="127.0.0.1", help="Host to bind to.")
@click.option("--port", default=8000, type=int, help="Port to bind to.")
def serve(mode, transport, host, port):
    """Start the TripIt MCP server."""
    credentials = load_credentials()
    mcp = create_server(mode, credentials)

    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport=transport, host=host, port=port)


@cli.command()
def setup():
    """Run interactive OAuth setup flow."""
    run_oauth_setup()


if __name__ == "__main__":
    cli()
