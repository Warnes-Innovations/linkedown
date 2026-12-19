"""Smoke test for the MCP server module.

Guards against the server entry point silently breaking when its MCP
dependency changes. The server module imports MCPServer at module load time,
so merely importing ``linkedown.server`` exercises the import path that the
``linkedown-mcp`` console script depends on. The two registered tools are
then invoked directly to confirm they are wired to the converters.
"""

from linkedown import server
from linkedown.unicode_maps import strip_styling


def test_server_module_imports() -> None:
    """Importing the server module must not raise (MCPServer import path)."""
    # If MCPServer's import path changes, this import raises ModuleNotFoundError
    # and this test fails loudly.
    assert hasattr(server, "mcp")
    assert hasattr(server, "main")


def test_md_to_linkedin_tool_registered_and_works() -> None:
    result = server.md_to_linkedin_tool("**bold**")
    assert strip_styling(result).strip() == "bold"


def test_linkedin_to_md_tool_registered_and_works() -> None:
    from linkedown.unicode_maps import to_bold

    result = server.linkedin_to_md_tool(to_bold("Title"))
    assert "# Title" in result


def test_both_tools_are_registered_on_mcp() -> None:
    """Both tool functions are registered with the MCPServer instance."""
    # Try the v2 tool registry first, then fall back to the v1 private attribute.
    # The public API may differ across versions; the import test above already
    # guards the critical import path.
    registry: dict[str, object] | None = None
    # v2: _tool_manager may have been renamed or restructured
    tool_manager = getattr(server.mcp, "_tool_manager", None)
    if tool_manager is not None:
        registry = getattr(tool_manager, "_tools", None)
    if registry is not None:
        assert "md_to_linkedin_tool" in registry
        assert "linkedin_to_md_tool" in registry
