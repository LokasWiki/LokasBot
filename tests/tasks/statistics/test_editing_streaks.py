import os
from datetime import date, timedelta

from tasks.statistics import editing_streaks as report


def test_sample_dates_cover_window():
    start = date(2025, 12, 28)
    dates = report.build_sample_dates(start)
    assert len(dates) == 21
    assert len(set(dates)) == 21
    assert dates[0] == start
    assert dates[-1] == start + timedelta(days=364)
    assert all(start <= day < start + timedelta(days=365) for day in dates)
    assert report.ts_boundary(date(2026, 1, 2)) == "20260102000000"


def test_extend_streak_handles_chunks_and_stops_at_gap():
    start = date(2020, 1, 10)
    present = {
        report.date_key(start - timedelta(days=n))
        for n in (1, 2, 3, 4, 5)
    }
    calls = []

    def fetch(lower, upper):
        calls.append((lower, upper))
        end = upper.date() if hasattr(upper, "date") else upper
        days = []
        current = lower
        while current < end:
            if report.date_key(current) in present:
                days.append(report.date_key(current))
            current += timedelta(days=1)
        return days

    total, earliest = report.extend_streak(fetch, start, 365, chunk_days=2)
    assert total == 370
    assert earliest == date(2020, 1, 5)
    assert len(calls) >= 3


def test_extend_streak_no_previous_day():
    start = date(2020, 1, 10)
    total, earliest = report.extend_streak(lambda lo, hi: [], start, 365)
    assert total == 365
    assert earliest == start


def test_columns_and_page_text():
    row = {
        "actor_id": 17,
        "actor_name": "New user message",
        "days": 4139,
        "start": date(2015, 8, 30),
    }
    assert report.user_link(row, [row], 0) == "[[مستخدم:New user message]]"
    assert report.days_value(row, [row], 0) == "4139"
    assert report.start_value(row, [row], 0) == "2015-08-30"
    assert report.user_link({"actor_name": None}, [], 0) == "[[مستخدم:]]"
    assert [c[0] for c in report.columns] == [
        "المستخدم",
        "الأيام المتتالية",
        "بداية السلسلة",
    ]
    text = report.build_page_text([row], report.STUB_USER)
    assert "New user message" in text
    assert "BOT_TABLE_BODY" not in text
    assert os.path.exists(
        os.path.join(os.path.dirname(report.__file__), report.STUB_ARTICLE)
    )


def test_report_names():
    assert report.PAGE_NAME_USER.endswith("أطول السلاسل النشطة لتعديل المستخدمين")
    assert report.PAGE_NAME_ARTICLE.endswith("أطول السلاسل النشطة لتعديل المقالات")
