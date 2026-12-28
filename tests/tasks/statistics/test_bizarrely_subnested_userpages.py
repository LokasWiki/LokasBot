import os

from tasks.statistics import bizarrely_subnested_userpages as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/صفحات مستخدمين متداخلة بشكل غريب"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "bizarrely_subnested_userpages.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "7" in stub


def test_query_uses_slash_count_and_namespaces():
    assert "page_namespace IN (2, 3)" in report.query
    assert "> 7" in report.query
    assert "LIMIT 500" in report.query


def test_formatters():
    row = {
        "ns": 2,
        "title": "ClueBot/Indices/مثال/اختبار".encode("utf-8"),
        "title length": 30,
        "size": 106,
        "count": 9.0,
    }
    assert report.namespace_name(row, [], 0) == "{{ns:2}}"
    assert (
        report.title_link(row, [], 0)
        == "[[{{ns:2}}:ClueBot/Indices/مثال/اختبار|ClueBot/Indices/مثال/اختبار]]"
    )
    assert report.title_length(row, [], 0) == "30"
    assert report.page_size(row, [], 0) == "106"
    assert report.slash_count(row, [], 0) == "9"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "النطاق",
        "العنوان",
        "طول العنوان",
        "الحجم",
        "عدد الشرطات المائلة",
    ]
