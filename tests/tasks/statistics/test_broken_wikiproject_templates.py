import os

from tasks.statistics import broken_wikiproject_templates as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/قوالب مشروع ويكي المكسورة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "broken_wikiproject_templates.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "مشروع ويكي" in stub


def test_query_uses_arabic_prefix_and_excludes_assessment_subpages():
    assert "lt_title LIKE 'مشروع_ويكي%'" in report.query
    assert "%/الأهمية" in report.query
    assert "%/الصنف" in report.query
    assert "%/importance" in report.query
    assert "%/class" in report.query
    assert "dbr link" not in report.query


def test_formatters():
    row = {
        "Template": "مشروع_ويكي_علم_الأحياء".encode("utf-8"),
        "Transclusions": 6,
    }
    assert (
        report.template_link(row, [], 0)
        == "[[قالب:مشروع_ويكي_علم_الأحياء]]"
    )
    assert report.transclusions_count(row, [], 0) == "6"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "القالب",
        "عدد التضمينات",
    ]
