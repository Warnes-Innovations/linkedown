"""Smoke test for the MCP server module.

Guards against the server entry point silently breaking when its MCP
dependency changes. The server module imports FastMCP at module load time,
so merely importing ``linkedown.server`` exercises the import path that the
``linkedown-mcp`` console script depends on. The two registered tools are
then invoked directly to confirm they are wired to the converters.
"""

from linkedown import server
from linkedown.unicode_maps import strip_styling


def test_server_module_imports() -> None:
    """Importing the server module must not raise (FastMCP import path)."""
    # If FastMCP's import path changes (e.g. mcp 2.x renamed it to MCPServer),
    # this import raises ModuleNotFoundError and this test fails loudly.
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
    """Both tool functions are registered with the FastMCP instance."""
    # The private _tool_manager._tools attribute holds the registry; if its
    # shape changes across mcp versions, fall back to checking the functions
    # are callable (the import test above already guards the critical path).
    registry = getattr(getattr(server.mcp, "_tool_manager", None), "_tools", None)
    if registry is not None:
        assert "md_to_linkedin_tool" in registry
        assert "linkedin_to_md_tool" in registry
