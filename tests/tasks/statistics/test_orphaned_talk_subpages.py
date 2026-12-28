import os

from tasks.statistics import orphaned_talk_subpages as report


def test_report_page_and_stub_exist():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش فرعية بلا صفحة أصلية"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__), "stub", "orphaned_talk_subpages.txt"
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "BOT_USER_NAME" in stub


def test_query_uses_linked_arabic_g8_template():
    assert "lt_title = 'G8-exempt'" in report.query
    assert "lt_namespace = 10" in report.query
    assert "قالب:G8-exempt" in report.query


def test_page_link_uses_namespace_magic_word():
    row = {"page_namespace": 1, "page_title": b"Hazem03/\xd8\xa3\xd8\xb1\xd8\xb4\xd9\x8a\xd9\x81_1"}
    assert report.page_with_namespace(row, [], 0) == (
        "[[{{ns:1}}:Hazem03/أرشيف_1]]"
    )


def test_columns_match_table_shape():
    names = [column[0] for column in report.columns]
    assert names == ["الرقم", "الصفحة"]
