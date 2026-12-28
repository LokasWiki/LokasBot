import os

from tasks.statistics import unused_non_free_files as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/ملفات غير حرة غير مستخدمة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "unused_non_free_files.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "جميع الملفات غير الحرة" in stub


def test_query_uses_arabic_categories_and_mainspace_links():
    assert "lt1.lt_title = 'جميع_الملفات_غير_الحرة'" in report.query
    assert "lt_title = 'ملفات_غير_حرة_يتيمة'" in report.query
    assert "img.page_namespace = 6" in report.query
    assert "il_from_namespace = 0" in report.query
    assert "img.page_is_redirect = 0" in report.query
    assert "LIMIT 2000" in report.query


def test_file_link_formatter():
    row = {"file": "Example_file_name.png".encode("utf-8")}
    assert (
        report.file_link(row, [row], 0)
        == "[[:ملف:Example_file_name.png|Example file name.png]]"
    )
    assert report.file_link({"file": None}, [], 0) == "[[:ملف:|]]"


def test_columns():
    assert [column[0] for column in report.columns] == ["الملف"]
