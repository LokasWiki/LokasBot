import os

from tasks.statistics import unprotected_templates_with_many_transclusions as report


def test_page_name_and_stub():
    assert report.PAGE_NAME == (
        "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير محمية كثيرة التضمين"
    )
    stub_path = os.path.join(
        os.path.dirname(report.__file__),
        "stub",
        "unprotected_templates_with_many_transclusions.txt",
    )
    with open(stub_path, encoding="utf-8") as handle:
        stub = handle.read()
    assert "BOT_TABLE_BODY" in stub
    assert "500" in stub


def test_normalize_template_title():
    assert report.normalize_template_title("قالب:رئيسي آخر") == "رئيسي_آخر"
    assert report.normalize_template_title("Template:Yesno") == "Yesno"
    assert report.normalize_template_title("قالب:أ/ب") == "أ/ب"


def test_build_report_rows_filters_threshold_existence_and_protection():
    candidates = [
        {"title": "قالب:محمي", "count": 900},
        {"title": "قالب:ناقص", "count": 800},
        {"title": "قالب:كثير", "count": 1200},
        {"title": "قالب:قليل", "count": 500},
        {"title": "قالب:مكرر", "count": 700},
        {"title": "وحدة:وحدة", "count": 9999},
    ]
    existing = {"محمي", "كثير", "قليل", "مكرر", "مفقود"}
    protected = {"محمي"}
    rows = report.build_report_rows(candidates, existing, protected)
    assert rows == [
        {"title": "كثير", "count": 1200},
        {"title": "مكرر", "count": 700},
    ]


def test_fetch_api_templates_paginates_and_stops_below_floor():
    class FakeRequest:
        def __init__(self, data):
            self.data = data

        def submit(self):
            return self.data

    class FakeSite:
        def __init__(self):
            self.calls = []

        def simple_request(self, **kwargs):
            self.calls.append(kwargs)
            offset = kwargs['qpoffset']
            if offset == 0:
                return FakeRequest({
                    'query': {'querypage': {'results': [
                        {'ns': 828, 'title': 'وحدة:Yesno', 'value': '5000'},
                        {'ns': 10, 'title': 'قالب:كثير', 'value': '1000'},
                    ]}},
                    'continue': {'qpoffset': 2},
                })
            return FakeRequest({
                'query': {'querypage': {'results': [
                    {'ns': 10, 'title': 'قالب:قليل', 'value': '500'},
                    {'ns': 10, 'title': 'قالب:قريب', 'value': '399'},
                ]}},
            })

    site = FakeSite()
    rows = report.fetch_api_templates(site)
    assert rows == [
        {'title': 'قالب:كثير', 'count': 1000},
        {'title': 'قالب:قليل', 'count': 500},
    ]
    assert len(site.calls) == 2


def test_formatters_and_sql_queries():
    row = {'title': 'رئيسي_آخر', 'count': 3559084}
    assert report.template_link(row, [row], 0) == "[[قالب:رئيسي_آخر|رئيسي آخر]]"
    assert report.transclusion_count(row, [row], 0) == "3559084"
    assert report.row_number(row, [row], 0) == 1
    assert "page_namespace = 10" in report.EXISTING_TEMPLATE_QUERY
    assert "pr_type = 'edit'" in report.PROTECTED_TEMPLATE_QUERY
    assert "pr_level = 'sysop'" in report.PROTECTED_TEMPLATE_QUERY
