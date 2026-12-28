import os

from tasks.statistics import largest_unassessed_articles as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/أكبر المقالات غير المقيَّمة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "largest_unassessed_articles.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "500" in stub


def test_query_columns_and_limit():
    assert "page_assessments" in report.query
    assert "LIMIT 500" in report.query
    assert "`Size (bytes)`" in report.query
    assert "`Number of WikiProjects`" in report.query


def test_formatters():
    row = {
        "Article": "قائمة_الأعلام_المعرضة".encode("utf-8"),
        "Size (bytes)": 1020052,
        "Create Date": "2025-12-27",
        "Number of WikiProjects": 3,
    }
    assert report.article_link(row, [], 0) == "[[قائمة_الأعلام_المعرضة]]"
    assert report.size(row, [], 0) == "1020052"
    assert report.create_date(row, [], 0) == "2025-12-27"
    assert report.wiki_projects_count(row, [], 0) == "3"
    row.update({"Create Date": None})
    assert report.create_date(row, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "المقالة",
        "الحجم (بايت)",
        "تاريخ الإنشاء",
        "عدد مشاريع الويكي",
    ]
