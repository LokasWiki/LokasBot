import os

from tasks.statistics import filenames_with_multiple_extensions as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/أسماء ملفات متعددة الامتدادات"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "filenames_with_multiple_extensions.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert ".png.webp" in stub


def test_query_filters_file_namespace_and_extensions():
    assert "page_namespace = 6" in report.query
    assert "REGEXP" in report.query
    assert "LOWER(page_title)" in report.query


def test_formatter():
    row = {"page": "Example_image.svg.png".encode("utf-8")}
    assert report.file_link(row, [], 0) == "[[:ملف:Example_image.svg.png|Example image.svg.png]]"
    assert report.file_link({"page": None}, [], 0) == "[[:ملف:|]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["الملف"]
