import os

from tasks.statistics import userpages_with_domain_in_titles as report


def test_page_name_and_stub():
    assert report.page_name == (
        'ويكيبيديا:تقارير قاعدة البيانات/صفحات مستخدمين تحتوي ".com" في عناوينها'
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "userpages_with_domain_in_titles.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert ".com" in stub


def test_query_uses_tld_boundaries_and_skips_coibot():
    assert "page_namespace = 2" in report.query
    assert "COIBot%" in report.query
    assert "page_title LIKE '%/%.co/%'" in report.query
    assert "page_title LIKE '%/%.com'" in report.query
    assert "%/%.co%" not in report.query


def test_formatters():
    row = {
        "title": "مستخدم/الموقع.com".encode("utf-8"),
        "title length": 17,
        "size": 5415,
    }
    assert report.userpage_link(row, [], 0) == "[[مستخدم:مستخدم/الموقع.com]]"
    assert report.title_length(row, [], 0) == "17"
    assert report.page_size(row, [], 0) == "5415"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "العنوان",
        "طول العنوان",
        "الحجم",
    ]
