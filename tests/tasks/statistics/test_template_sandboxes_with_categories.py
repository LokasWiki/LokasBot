import os

from tasks.statistics import template_sandboxes_with_categories as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/ملاعب القوالب المصنفة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "template_sandboxes_with_categories.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "ملاعب القوالب" in stub


def test_query_uses_linked_arabic_categories():
    assert "'صناديق_رسائل_ملفات'" in report.query
    assert "'مقالات_تستند_على_ويكي_بيانات'" in report.query
    assert "'قوالب_تستند_على_وحدات_لوا'" in report.query
    assert "'قوالب_تنسخ'" in report.query
    assert "'File_message_boxes'" not in report.query
    assert "'Lists_based_on_Wikidata'" not in report.query


def test_query_sandbox_filters():
    assert "page_namespace = 10" in report.query
    assert "page_title LIKE '%/%sandbox%'" in report.query
    assert "LIMIT 2000" in report.query


def test_formatter():
    row = {"page_title": "قالب_تجريبي/sandbox".encode("utf-8")}
    assert report.template_link(row, [], 0) == "[[قالب:قالب_تجريبي/sandbox]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["الرقم", "القالب"]
