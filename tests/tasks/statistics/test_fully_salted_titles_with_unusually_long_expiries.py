import os

from tasks.statistics import fully_salted_titles_with_unusually_long_expiries as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/عناوين محمية لفترات طويلة بشكل غير معتاد"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "fully_salted_titles_with_unusually_long_expiries.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "سنة أو أكثر" in stub


def test_query_filters_long_sysop_creation_protection():
    assert "protected_titles" in report.query
    assert "pt_create_perm = 'sysop'" in report.query
    assert "INTERVAL 1 YEAR" in report.query
    assert "pt_expiry != 'infinity'" in report.query


def test_formatters():
    row = {
        "No.": 1,
        "page": "Example_page".encode("utf-8"),
        "protecting_admin": "Admin".encode("utf-8"),
        "date_protected": "2025-02-26",
        "date_expiry": "2028-01-01",
        "reason": "سبب {{اختبار}}".encode("utf-8"),
        "ns": 0,
    }
    assert report.row_number(row, [row], 0) == 1
    assert report.page_link(row, [row], 0) == "[[Example_page|Example page]]"
    assert report.admin_link(row, [row], 0) == "[[مستخدم:Admin|Admin]]"
    assert report.date_value(row, [row], 0) == "2025-02-26"
    assert report.expiry_value(row, [row], 0) == "2028-01-01"
    assert report.reason_value(row, [row], 0) == "سبب &#123;&#123;اختبار}}"

    talk = dict(row, ns=1, page=b"User_talk:Example")
    assert report.page_link(talk, [talk], 0) == "[[{{ns:1}}:User_talk:Example|User talk:Example]]"
    assert report.reason_value(dict(row, reason=None), [row], 0) == ""


def test_columns():
    assert [column[0] for column in report.columns] == [
        "رقم",
        "العنوان",
        "الإداري الحامي",
        "تاريخ الحماية",
        "تاريخ انتهاء الحماية",
        "السبب",
    ]
