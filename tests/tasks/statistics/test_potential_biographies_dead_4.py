import os

from tasks.statistics import potential_biographies_dead_4 as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/سير ذاتية محتملة لأشخاص متوفين (4)"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "potential_biographies_dead_4.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "100 و200" in stub


def test_build_query_uses_arabic_birth_categories_and_death_exclusion():
    query = report.build_query(2026)
    assert "'مواليد_1826'" in query
    assert "'مواليد_1925'" in query
    assert "'مواليد_1926'" not in query
    assert "'مواليد_عقد_1820'" in query
    assert "'مواليد_عقد_1920'" in query
    assert "'مواليد_القرن_19'" in query
    assert "lt2.lt_title LIKE 'وفيات_%'" in query
    assert "LIMIT 2000" in query
    assert "lt.lt_namespace = 14" in query
    assert "p.page_namespace = 0" in query


def test_formatters():
    row = {
        "biography": "آموس_توماس_(سياسي)".encode("utf-8"),
        "birth_cat": "مواليد_1826".encode("utf-8"),
    }
    assert report.biography_link(row, [row], 0) == "[[آموس_توماس_(سياسي)]]"
    assert (
        report.birth_category_link(row, [row], 0)
        == "[[:تصنيف:مواليد_1826|مواليد 1826]]"
    )
    assert report.biography_link({"biography": None}, [], 0) == "[[]]"
    assert report.birth_category_link({"birth_cat": None}, [], 0) == "[[:تصنيف:|]]"


def test_columns():
    assert [column[0] for column in report.columns] == [
        "السيرة الذاتية",
        "تصنيف الميلاد",
    ]
