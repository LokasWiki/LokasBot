import os

from tasks.statistics import orphaned_file_talk_pages as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش ملفات يتيمة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "orphaned_file_talk_pages.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "نقاش الملفات" in stub


def test_query_finds_orphan_file_talk():
    assert "p.page_namespace = 7" in report.query
    assert "f.page_namespace = 6" in report.query
    assert "f.page_id IS NULL" in report.query


def test_formatters():
    row = {"page": "مثال.png".encode("utf-8"), "size": 123}
    assert report.page_link(row, [], 0) == "[[نقاش الملف:مثال.png|مثال.png]]"
    assert report.size_value(row, [], 0) == "123"
    assert report.page_link({"page": None}, [], 0) == "[[نقاش الملف:|]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["صفحة النقاش", "الحجم (بايت)"]
