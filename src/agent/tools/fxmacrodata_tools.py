"""Macroeconomic tools stub (disabled in A-share slim build)."""

from typing import Any, List


def fxmacrodata_tool_names(*operations: str) -> List[str]:
    """Return empty tool list when FXMacroData is excluded."""
    return []


ALL_FXMACRODATA_TOOLS: List[Any] = []
