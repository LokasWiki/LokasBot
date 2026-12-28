import os

from tasks.statistics import orphans_not_tagged_as_orphans as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/مقالات يتيمة غير موسومة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "orphans_not_tagged_as_orphans.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "قالب:يتيمة" in stub


def test_query_uses_linked_arabic_categories():
    assert "'ألقاب_النسب'" in report.query
    assert "'أسماء_شخصية'" in report.query
    assert "'جميع_مقالات_المجموعات_المفهرسة'" in report.query
    assert "'تحويلات_إلى_ويكاموس'" in report.query
    assert "'جميع_المقالات_اليتيمة'" in report.query
    assert "Surnames" not in report.query


def test_row_formatters_decode_values():
    row = {
        "Article": "مقالة_تجريبية".encode("utf-8"),
        "Short description": None,
        "Created": "2026-12-28",
    }
    assert report.article_link(row, [], 0) == "[[مقالة_تجريبية]]"
    assert report.short_description(row, [], 0) == ""
    assert report.created_date(row, [], 0) == "2026-12-28"
    row["Short description"] = "وصف".encode("utf-8")
    assert report.short_description(row, [], 0) == "وصف"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "الرقم",
        "المقالة",
        "الوصف القصير",
        "تاريخ الإنشاء",
    ]
