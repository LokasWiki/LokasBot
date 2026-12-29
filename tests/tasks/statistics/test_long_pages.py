import os

from tasks.statistics import long_pages as report


def test_namespace_catalog():
    assert len(report.NAMESPACES) == 32
    assert len({entry["en"] for entry in report.NAMESPACES}) == 32
    assert len({report.build_page_title(entry) for entry in report.NAMESPACES}) == 32
    assert not {118, 119, 126, 127} & {entry["ns"] for entry in report.NAMESPACES}
    assert {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 100, 101, 710, 711, 828, 829, 1728, 1729} <= {
        entry["ns"] for entry in report.NAMESPACES
    }


def test_query_builder():
    talk = next(e for e in report.NAMESPACES if e["en"] == "Talk")
    assert report.build_query(talk) == (
        "SELECT page_title AS title, page_len AS size FROM page "
        "WHERE page_namespace = 1 ORDER BY page_len DESC LIMIT 1000;"
    )
    no_sub = next(e for e in report.NAMESPACES if e["en"] == "User talk (no subpages)")
    assert "WHERE page_namespace = 3 AND page_title NOT LIKE '%/%'" in report.build_query(no_sub)
    assert "LIMIT 2000;" in report.build_query(no_sub)


def test_titles_and_stub():
    no_sub = next(e for e in report.NAMESPACES if e["en"] == "Portal talk (no subpages)")
    assert report.build_page_title(no_sub) == (
        "ويكيبيديا:تقارير قاعدة البيانات/الصفحات الطويلة/نقاش البوابة (بلا صفحات فرعية)"
    )
    text = report.build_page_text({"label": "وحدة"}, "<table/>")
    assert "نطاق وحدة" in text
    assert "BOT_TABLE_BODY" not in text
    assert "<table/>" in text
    assert os.path.exists(
        os.path.join(os.path.dirname(report.__file__), "stub", "long_pages_namespace.txt")
    )


def test_columns_and_formatters():
    columns = report.build_columns({"label": "وحدة", "ns": 828})
    assert [column[0] for column in columns] == ["وحدة", "الحجم (بايت)"]
    title_link = columns[0][2]
    size = columns[1][2]
    row = {"title": "Test/Sub_page".encode("utf-8"), "size": 12345}
    assert title_link(row, [row], 0) == "[[:{{ns:828}}:Test/Sub_page|Test/Sub page]]"
    assert size(row, [row], 0) == "12345"


def test_category_and_file_links_are_inline():
    for ns, label in [(14, "تصنيف"), (6, "ملف")]:
        title_link = report.build_columns({"label": label, "ns": ns})[0][2]
        row = {"title": "Example_page".encode("utf-8"), "size": 10}
        assert title_link(row, [row], 0) == f"[[:{{{{ns:{ns}}}}}:Example_page|Example page]]"
        assert title_link(row, [row], 0).startswith("[[:{{ns:")
