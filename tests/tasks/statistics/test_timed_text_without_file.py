import os

from tasks.statistics import timed_text_without_file as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/نصوص زمنية بلا ملف مطابق"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "timed_text_without_file.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "TimedText" in stub


def test_query_filters_timedtext_without_file():
    assert "p.page_namespace = 710" in report.query
    assert "f.page_namespace = 6" in report.query
    assert "f.page_id IS NULL" in report.query
    assert "REGEXP_REPLACE" in report.query


def test_formatters():
    row = {
        "page": "Example.webm".encode("utf-8"),
        "base": "Example.webm".encode("utf-8"),
    }
    assert report.page_link(row, [], 0) == "[[نص زمني:Example.webm|Example.webm]]"
    assert report.file_link(row, [], 0) == "[[ملف:Example.webm|Example.webm]]"
    assert report.page_link({"page": None}, [], 0) == "[[نص زمني:|]]"


def test_columns():
    assert [c[0] for c in report.columns] == ["صفحة النص الزمني", "الملف المقابل"]
