import os

from tasks.statistics import uncategorized_templates as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير مصنفة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "uncategorized_templates.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "Navbox" in stub


def test_query_uses_linked_arabic_categories():
    for cat in (
        "'صناديق_رسائل_ملفات'",
        "'مقالات_تستند_على_ويكي_بيانات'",
        "'قوالب_تستند_على_وحدات_لوا'",
        "'صفحات_غير_مفهرسة'",
        "'قوالب_ويكيبيديا'",
        "'قوالب_ويكيبيديا_تنسخ_تلقائيا'",
    ):
        assert cat in report.query
    for old in (
        "'File_message_boxes'",
        "'Lists_based_on_Wikidata'",
        "'Lua-based_templates'",
        "'Noindexed_pages'",
        "'Wikipedia_templates'",
    ):
        assert old not in report.query


def test_query_navbox_and_exclusions():
    assert "lt_namespace=828 AND lt_title='Navbox'" in report.query
    assert "'Did_you_know'" in report.query
    assert "LIMIT 1000" in report.query


def test_formatters():
    row = {"page_title": "قالب_تجريبي".encode("utf-8"), "Navbox": "Yes"}
    assert report.template_link(row, [], 0) == "[[قالب:قالب_تجريبي]]"
    assert report.navbox_status(row, [], 0) == "نعم"
    row["Navbox"] = ""
    assert report.navbox_status(row, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "الرقم",
        "القالب",
        "صندوق تصفح",
    ]
