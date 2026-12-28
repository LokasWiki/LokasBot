import os

from tasks.statistics import indefinitely_fully_protected_redirects as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/تحويلات محمية حماية كاملة غير محددة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "indefinitely_fully_protected_redirects.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "حماية كاملة" in stub


def test_query_uses_arabic_template_and_full_protection():
    assert "{{رابط صفحة بدون تحويل|" in report.query
    assert "REPLACE(page_title, '_', ' ')" in report.query
    assert "pr_level = 'sysop'" in report.query
    assert "pr_expiry = 'infinity'" in report.query
    assert "page_is_redirect = 1" in report.query


def test_formatters():
    row = {
        "Redirect": "{{رابط صفحة بدون تحويل|مثال}}".encode("utf-8"),
        "Protector": "Meno25".encode("utf-8"),
        "Timestamp": "2018-09-20 21:47:08",
        "Action": b"move_prot",
        "Reason": "سبب".encode("utf-8"),
    }
    assert report.redirect_link(row, [], 0) == "{{رابط صفحة بدون تحويل|مثال}}"
    assert report.protector_link(row, [], 0) == "[[مستخدم:Meno25|Meno25]]"
    assert report.timestamp(row, [], 0) == "2018-09-20 21:47:08"
    assert report.action(row, [], 0) == "نقل الحماية"
    assert report.reason(row, [], 0) == "سبب"
    row.update({"Protector": None, "Action": b"custom", "Reason": None})
    assert report.protector_link(row, [], 0) == ""
    assert report.action(row, [], 0) == "custom"
    assert report.reason(row, [], 0) == ""


def test_columns():
    assert [c[0] for c in report.columns] == [
        "التحويلة",
        "الحامي",
        "التاريخ",
        "الإجراء",
        "السبب",
    ]
