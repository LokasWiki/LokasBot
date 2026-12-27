from pathlib import Path

FILES = [
    "tasks/maintenance/task/protection/protection_add.py",
    "tasks/maintenance/task/protection/protection_remove.py",
    "tasks/maintenance/task/portals_merge.py",
]


def test_maintenance_helpers_use_save_guard():
    root = Path(__file__).resolve().parents[3]
    for rel in FILES:
        source = (root / rel).read_text(encoding="utf-8")
        assert "save_page_skipping_locked(" in source, rel
        assert "page.save(" not in source, rel
