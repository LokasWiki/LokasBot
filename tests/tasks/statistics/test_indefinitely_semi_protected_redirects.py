import os

from tasks.statistics import indefinitely_semi_protected_redirects as report


def test_page_name_and_stub():
    assert report.page_name == (
        "ويكيبيديا:تقارير قاعدة البيانات/تحويلات محمية حماية جزئية غير محددة"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "indefinitely_semi_protected_redirects.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "حماية جزئية" in stub


def test_query_uses_arabic_template_and_semi_protection():
    assert "{{رابط صفحة بدون تحويل|" in report.query
    assert "pr_level = 'autoconfirmed'" in report.query
    assert "pr_expiry = 'infinity'" in report.query
    assert "page_is_redirect = 1" in report.query


def test_formatters():
    row = {
        "Redirect": "{{رابط صفحة بدون تحويل|مثال}}".encode("utf-8"),
        "Protector": "Michel Bakni".encode("utf-8"),
        "Timestamp": "2026-06-28 18:07:41",
        "Action": b"move_prot",
        "Reason": "نقل".encode("utf-8"),
    }
    assert report.redirect_link(row, [], 0) == "{{رابط صفحة بدون تحويل|مثال}}"
    assert report.protector_link(row, [], 0) == "[[مستخدم:Michel Bakni|Michel Bakni]]"
    assert report.timestamp(row, [], 0) == "2026-06-28 18:07:41"
    assert report.action(row, [], 0) == "نقل الحماية"
    assert report.reason(row, [], 0) == "نقل"


def test_columns():
    assert [c[0] for c in report.columns] == [
        "التحويلة",
        "الحامي",
        "التاريخ",
        "الإجراء",
        "السبب",
    ]
