import os

from tasks.statistics import oldest_articles_not_included_in_wikiprojects as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/أقدم المقالات غير المندرجة في مشاريع ويكي"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "oldest_articles_not_included_in_wikiprojects.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "500" in stub


def test_query_uses_arabic_categories_and_main_page_id():
    assert "جميع_مقالات_المجموعات_المفهرسة" in report.query
    assert "تحويلات_وصلات_إنترويكي_اللينة" in report.query
    assert "9587854" in report.query
    assert "LIMIT 500" in report.query


def test_formatters_localize_status():
    row = {
        "Article": "مثال".encode("utf-8"),
        "Create Date": "2003-10-06",
        "Size (bytes)": 10163,
        "Status": "Missing Talk",
    }
    assert report.article_link(row, [], 0) == "[[مثال]]"
    assert report.create_date(row, [], 0) == "2003-10-06"
    assert report.size(row, [], 0) == "10163"
    assert report.status(row, [], 0) == "صفحة النقاش مفقودة"
    row.update({"Status": "No Listed WikiProjects"})
    assert report.status(row, [], 0) == "لا توجد مشاريع ويكي مدرجة"
    row.update({"Status": b"Unknown", "Create Date": None})
    assert report.status(row, [], 0) == "Unknown"
    assert report.create_date(row, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "المقالة",
        "تاريخ الإنشاء",
        "الحجم (بايت)",
        "الحالة",
    ]
