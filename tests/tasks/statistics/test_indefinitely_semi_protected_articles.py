import os

from tasks.statistics import indefinitely_semi_protected_articles as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/مقالات محمية حماية جزئية غير محددة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "indefinitely_semi_protected_articles.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "حماية جزئية" in stub


def test_query_filters_semi_protected_articles():
    assert "pr_level = 'autoconfirmed'" in report.query
    assert "pr_expiry = 'infinity'" in report.query
    assert "page_is_redirect = 0" in report.query
    assert "page_namespace = 0" in report.query


def test_formatters():
    row = {
        "article": "مثال".encode("utf-8"),
        "protector": "Michel Bakni".encode("utf-8"),
        "date": "2026-06-28",
        "reason": "سبب {{اختبار}}".encode("utf-8"),
    }
    assert report.article_link(row, [], 0) == "[[مثال|مثال]]"
    assert report.protector_link(row, [], 0) == "[[مستخدم:Michel Bakni|Michel Bakni]]"
    assert report.date_value(row, [], 0) == "2026-06-28"
    assert report.reason_value(row, [], 0) == "سبب &#123;&#123;اختبار}}"
    assert report.protector_link({"protector": None}, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "المقالة",
        "الحامي",
        "التاريخ",
        "السبب",
    ]
