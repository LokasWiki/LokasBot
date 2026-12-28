import os

from tasks.statistics import old_deletion_discussions as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/نقاشات الحذف القديمة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "old_deletion_discussions.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "30 يوماً" in stub


def test_query_uses_arabic_categories_and_30_day_cutoff():
    assert "'صفحات_للحذف'" in report.query
    assert "'صفحات_للنقل'" in report.query
    assert "INTERVAL 30 DAY" in report.query
    assert "p.page_namespace <> 0 AND lt.lt_title = 'صفحات_للحذف'" in report.query
    assert "LIMIT 1000" in report.query


def test_formatters():
    row = {
        "ns": 0,
        "page": "مثال_مقالة".encode("utf-8"),
        "timestamp": "2026-06-01 11:24",
        "category": "صفحات_للحذف".encode("utf-8"),
    }
    assert report.namespace_name(row, [row], 0) == "{{ns:0}}"
    assert report.page_link(row, [row], 0) == "[[مثال_مقالة|مثال مقالة]]"
    assert report.timestamp(row, [row], 0) == "2026-06-01 11:24"
    assert (
        report.category_link(row, [row], 0)
        == "[[:تصنيف:صفحات_للحذف|صفحات للحذف]]"
    )
    talk = dict(row, ns=1, page="نقاش:Example".encode("utf-8"))
    assert report.page_link(talk, [talk], 0) == "[[{{ns:1}}:نقاش:Example|نقاش:Example]]"


def test_columns():
    assert [column[0] for column in report.columns] == [
        "النطاق",
        "الصفحة",
        "التاريخ",
        "التصنيف",
    ]
