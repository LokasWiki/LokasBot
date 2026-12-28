import os

from tasks.statistics import pages_with_most_distinct_editors_last_month as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/الصفحات الأكثر محررين مختلفين في الشهر الماضي"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "pages_with_most_distinct_editors_last_month.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "30" in stub


def test_query_uses_arabic_namespace_parser_function():
    assert "{{Namespace name" not in report.query
    assert "rc_namespace AS ns" in report.query
    assert "rc_namespace != 14" in report.query
    assert "INTERVAL 30 DAY" in report.query


def test_page_link_formatter():
    main_row = {"ns": 0, "page_title": "غادي_أيزنكوت".encode("utf-8")}
    assert report.page_link(main_row, [], 0) == "[[غادي_أيزنكوت]]"
    project_row = {"ns": 4, "page_title": "ميدان_الميدان".encode("utf-8")}
    assert report.page_link(project_row, [], 0) == "[[{{ns:4}}:ميدان_الميدان]]"


def test_distinct_authors_formatter():
    assert report.distinct_authors({"recent_distinct_authors": 435}, [], 0) == "435"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "الرقم",
        "الصفحة",
        "عدد المحررين المختلفين",
    ]
