import os

from tasks.statistics import short_descriptions_invalid_spaces as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/أوصاف قصيرة تحتوي على مسافات غير صالحة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "short_descriptions_invalid_spaces.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "U+0020" in stub


def test_query_checks_shortdesc_non_standard_spaces():
    assert "pp_propname = 'wikibase-shortdesc'" in report.query
    assert "page_namespace = 0" in report.query
    assert "&amp;nbsp;" in report.query
    assert "&amp;thinsp;" in report.query
    assert "LIMIT 1000" in report.query


def test_formatters():
    row = {
        "page": "Example_page",
        "short_description": "وصف&amp;nbsp;قصير".encode("utf-8"),
    }
    assert report.page_link(row, [row], 0) == "[[Example_page]]"
    assert report.short_description(row, [row], 0) == "وصف&amp;nbsp;قصير"
    escaped = dict(row, short_description="{{اختبار}}")
    assert report.short_description(escaped, [escaped], 0) == "&#123;&#123;اختبار}}"
    assert report.short_description(dict(row, short_description=None), [row], 0) == ""


def test_columns():
    assert [column[0] for column in report.columns] == ["العنوان", "الوصف القصير"]
