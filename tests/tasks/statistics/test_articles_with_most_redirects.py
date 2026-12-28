import os

from tasks.statistics import articles_with_most_redirects as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/المقالات الأكثر تحويلات"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "articles_with_most_redirects.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "التحويلات" in stub


def test_query_redirect_join():
    assert "JOIN\n  redirect" in report.query
    assert "page_namespace = 0" in report.query
    assert "rd_namespace = 0" in report.query
    assert "FETCH FIRST 1500 ROWS WITH TIES" in report.query


def test_formatters():
    row = {"Article": "مقالة_تجريبية".encode("utf-8"), "Redirects count": 42}
    assert report.article_link(row, [], 0) == "[[مقالة_تجريبية]]"
    assert report.redirects_count(row, [], 0) == "42"


def test_columns():
    assert [c[0] for c in report.columns] == ["الرقم", "المقالة", "عدد التحويلات"]
