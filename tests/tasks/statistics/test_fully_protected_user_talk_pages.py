import os

from tasks.statistics import fully_protected_user_talk_pages as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش مستخدمين محمية حماية كاملة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "fully_protected_user_talk_pages.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "حماية كاملة" in stub


def test_query_filters_full_protection_in_user_talk():
    assert "pr_level = 'sysop'" in report.query
    assert "page_namespace = 3" in report.query
    assert "log_type = 'protect'" in report.query


def test_formatters():
    row = {
        "page": "مستخدم_مثال".encode("utf-8"),
        "protector": "Michel Bakni".encode("utf-8"),
        "date": "2026-06-28",
        "expiry": b"infinity",
        "reason": "سبب {{اختبار}}".encode("utf-8"),
    }
    assert report.page_link(row, [], 0) == "[[نقاش المستخدم:مستخدم_مثال|مستخدم مثال]]"
    assert report.protector_link(row, [], 0) == "[[مستخدم:Michel Bakni|Michel Bakni]]"
    assert report.date_value(row, [], 0) == "2026-06-28"
    assert report.expiry_value(row, [], 0) == "دائم"
    assert report.expiry_value({"expiry": "2027-01-02 03:04:05"}, [], 0) == "2027-01-02"
    assert report.reason_value(row, [], 0) == "سبب &#123;&#123;اختبار}}"
    assert report.protector_link({"protector": None}, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "صفحة النقاش",
        "الحامي",
        "تاريخ الحماية",
        "انتهاء الحماية",
        "السبب",
    ]
