import os

from tasks.statistics import unusually_large_user_talk_pages as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش مستخدمين كبيرة بشكل غير معتاد"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "unusually_large_user_talk_pages.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "1,000,000" in stub


def test_query_filters_namespace_and_threshold():
    assert "page_namespace = 3" in report.query
    assert "page_len >= 1000000" in report.query
    assert "page_title NOT LIKE '%/%'" in report.query


def test_formatters():
    row = {"page": "مستخدم_مثال".encode("utf-8"), "size": 1234567}
    assert report.page_link(row, [], 0) == "[[نقاش المستخدم:مستخدم_مثال|مستخدم مثال]]"
    assert report.size_value(row, [], 0) == "1234567"
    assert report.page_link({"page": None}, [], 0) == "[[نقاش المستخدم:|]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["صفحة النقاش", "الحجم (بايت)"]
