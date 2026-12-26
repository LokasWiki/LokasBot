"""Static checks for the orphan-removal SQL query (issue #529, item 3)."""

import ast
from pathlib import Path

MODULE_PATH = (
    Path(__file__).resolve().parents[3]
    / "tasks"
    / "maintenance"
    / "data"
    / "orphan"
    / "remove.py"
)


def _custom_query() -> str:
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            getattr(target, "id", None) == "custom_query"
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise AssertionError("custom_query not found in remove.py")


def test_query_does_not_use_removed_pagelinks_pl_title():
    """pagelinks no longer has pl_title (unknown column error 1054)."""
    query = _custom_query()

    assert "pl_title" not in query
    assert "lt_title" in query
