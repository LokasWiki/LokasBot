import os

from tasks.statistics import transclusions_of_non_existent_templates as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير موجودة مستعملة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "transclusions_of_non_existent_templates.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "القوالب غير الموجودة" in stub


def test_query_filters_template_namespace_and_titles():
    assert "lt_namespace = 10" in report.query
    assert "page_content_model=\"wikitext\"" in report.query
    assert "p2.page_namespace != 2" in report.query
    assert "p2.page_namespace != 118" in report.query
    assert "LIMIT 1000" in report.query


def test_template_link_formatter():
    row = {"lt_title": "قالب_تجريبي".encode("utf-8")}
    assert report.template_link(row, [], 0) == "[[قالب:قالب_تجريبي]]"
    assert report.template_link({"lt_title": "Test"}, [], 0) == "[[قالب:Test]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["الرقم", "القالب"]
