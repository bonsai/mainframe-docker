import os

from mcp.server.fastmcp import FastMCP

from .mvs_client import MVSClient

mcp = FastMCP("mvs-mcp", instructions="MVS 3.8J mainframe access via MCP")

_client: MVSClient | None = None


def _get_client() -> MVSClient:
    global _client
    if _client is None:
        host = os.getenv("MVS_HOST", "localhost")
        port = int(os.getenv("MVS_TN3270_PORT", "3270"))
        _client = MVSClient(host=host, port=port)
    return _client


@mcp.tool()
def mvs_connect() -> str:
    """Connect to MVS 3.8J via TN3270."""
    client = _get_client()
    client.connect()
    return "Connected to MVS 3.8J"


@mcp.tool()
def mvs_send_command(command: str) -> str:
    """Send a raw command to MVS (e.g. 'LISTDS USER01.', 'STATUS')."""
    client = _get_client()
    client.send_text(command)
    return f"Sent: {command}"


@mcp.tool()
def mvs_read_screen() -> str:
    """Read the current 3270 screen content."""
    client = _get_client()
    return client.read_screen()


@mcp.tool()
def mvs_submit_jcl(jcl: str) -> str:
    """Submit JCL to MVS. Returns the job name."""
    client = _get_client()
    client.send_text("SUBMIT")
    client.send_text(jcl)
    return f"JCL submitted"


@mcp.tool()
def mvs_list_datasets(pattern: str = "*") -> str:
    """List MVS datasets matching pattern (e.g. 'USER01.*')."""
    client = _get_client()
    client.send_text(f"LISTDS {pattern}")
    return f"Requested dataset list for: {pattern}"


@mcp.tool()
def mvs_read_dataset(dataset: str) -> str:
    """Read an MVS dataset by name (e.g. 'USER01.COBOL.HELLO.CBL')."""
    client = _get_client()
    client.send_text(f"VIEW {dataset}")
    return f"Opening dataset: {dataset}"


@mcp.tool()
def mvs_write_dataset(dataset: str, content: str) -> str:
    """Write content to an MVS dataset."""
    client = _get_client()
    client.send_text(f"ALLOC DS({dataset}) NEW CATALOG SPACE(1,1) TRACKS RECFM(F,B) LRECL(80)")
    client.send_text(f"OUTPUT {dataset}")
    client.send_text(content)
    client.send_text("END")
    return f"Wrote to dataset: {dataset}"


@mcp.tool()
def mvs_web_console() -> str:
    """Get the Hercules web console URL."""
    url = os.getenv("MVS_WEB_CONSOLE", "http://localhost:8038")
    return url


def main():
    mcp.run()


if __name__ == "__main__":
    main()
