import os

from tasks.statistics import orphans_with_incoming_links as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/مقالات يتيمة لها وصلات واردة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "orphans_with_incoming_links.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "3" in stub


def test_query_uses_arabic_orphan_category():
    assert "جميع_المقالات_اليتيمة" in report.query
    assert "All_orphaned_articles" not in report.query
    assert "HAVING" in report.query and "> 2" in report.query
    assert "LIMIT 500" in report.query


def test_formatters():
    row = {"page": "مثال".encode("utf-8"), "count": 130}
    assert report.article_link(row, [], 0) == "[[مثال]]"
    assert report.incoming_links_count(row, [], 0) == "130"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "المقالة",
        "عدد الوصلات الواردة",
    ]
