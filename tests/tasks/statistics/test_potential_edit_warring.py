import os

from tasks.statistics import potential_edit_warring as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/تخريب أو حروب تعديل محتملة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__), "stub", "potential_edit_warring.txt"
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "حرب تعديل" in stub


def test_query_uses_software_tags():
    for tag in ("mw-undo", "mw-rollback", "mw-manual-revert"):
        assert tag in report.query
    assert "page_restrictions" in report.query
    assert "logging_logindex" in report.query


def test_formatters_handle_bytes_str_and_none():
    row = {
        "Number of reverts": 5,
        "Title": "مقالة_تجريبية".encode("utf-8"),
        "rc_namespace": 0,
        "Protection": b"autoconfirmed",
        "Expiry": b"2027-01-03 23:15:00",
        "Last protection change": "2026-12-27 23:15:02",
    }
    assert report.reverts_count(row, [], 0) == "5"
    assert report.page_link(row, [], 0) == "[[مقالة_تجريبية]]"
    assert report.protection(row, [], 0) == "autoconfirmed"
    assert report.expiry(row, [], 0) == "2027-01-03 23:15:00"
    assert report.last_protection_change(row, [], 0) == "2026-12-27 23:15:02"

    row.update({
        "Title": "نقاش_المستخدم:مثال".encode("utf-8"),
        "rc_namespace": 3,
        "Protection": None,
        "Expiry": None,
        "Last protection change": None,
    })
    assert report.page_link(row, [], 0) == "[[{{ns:3}}:نقاش_المستخدم:مثال]]"
    assert report.protection(row, [], 0) == ""
    assert report.expiry(row, [], 0) == ""
    assert report.last_protection_change(row, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "عدد الاسترجاعات",
        "الصفحة",
        "الحماية",
        "انتهاء الحماية",
        "آخر تغيير للحماية",
    ]
