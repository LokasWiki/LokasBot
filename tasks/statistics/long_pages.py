"""Long pages reports for arwiki namespaces.

Ported from the enwiki [[Wikipedia:Database reports/Long pages]] family.
The four subpages for namespaces not configured on arwiki (Draft, Draft talk,
MOS and MOS talk) are intentionally skipped.
"""
import pywikibot

from tasks.statistics.module import ArticleTables, Database, File, Page

BASE_TITLE = "ويكيبيديا:تقارير قاعدة البيانات/الصفحات الطويلة/"
STUB_PATH = "stub/long_pages_namespace.txt"
NO_SUBPAGES_SUFFIX = " (بلا صفحات فرعية)"

NAMESPACES = [
    {"en": "Category", "ns": 14, "label": "تصنيف", "no_subpages": False, "limit": 1000},
    {"en": "Category talk", "ns": 15, "label": "نقاش التصنيف", "no_subpages": False, "limit": 1000},
    {"en": "Event", "ns": 1728, "label": "فعالية", "no_subpages": False, "limit": 1000},
    {"en": "Event talk", "ns": 1729, "label": "نقاش فعالية", "no_subpages": False, "limit": 1000},
    {"en": "File", "ns": 6, "label": "ملف", "no_subpages": False, "limit": 1000},
    {"en": "File talk", "ns": 7, "label": "نقاش الملف", "no_subpages": False, "limit": 1000},
    {"en": "File talk (no subpages)", "ns": 7, "label": "نقاش الملف", "no_subpages": True, "limit": 1000},
    {"en": "Help", "ns": 12, "label": "مساعدة", "no_subpages": False, "limit": 1000},
    {"en": "Help talk", "ns": 13, "label": "نقاش المساعدة", "no_subpages": False, "limit": 1000},
    {"en": "Help talk (no subpages)", "ns": 13, "label": "نقاش المساعدة", "no_subpages": True, "limit": 1000},
    {"en": "MediaWiki", "ns": 8, "label": "ميدياويكي", "no_subpages": False, "limit": 1000},
    {"en": "MediaWiki talk", "ns": 9, "label": "نقاش ميدياويكي", "no_subpages": False, "limit": 1000},
    {"en": "MediaWiki talk (no subpages)", "ns": 9, "label": "نقاش ميدياويكي", "no_subpages": True, "limit": 1000},
    {"en": "Module", "ns": 828, "label": "وحدة", "no_subpages": False, "limit": 1000},
    {"en": "Module talk", "ns": 829, "label": "نقاش الوحدة", "no_subpages": False, "limit": 1000},
    {"en": "Module talk (no subpages)", "ns": 829, "label": "نقاش الوحدة", "no_subpages": True, "limit": 1000},
    {"en": "Portal", "ns": 100, "label": "بوابة", "no_subpages": False, "limit": 1000},
    {"en": "Portal talk", "ns": 101, "label": "نقاش البوابة", "no_subpages": False, "limit": 1000},
    {"en": "Portal talk (no subpages)", "ns": 101, "label": "نقاش البوابة", "no_subpages": True, "limit": 1000},
    {"en": "Talk", "ns": 1, "label": "نقاش", "no_subpages": False, "limit": 1000},
    {"en": "Talk (no subpages)", "ns": 1, "label": "نقاش", "no_subpages": True, "limit": 1000},
    {"en": "Template", "ns": 10, "label": "قالب", "no_subpages": False, "limit": 1000},
    {"en": "Template talk", "ns": 11, "label": "نقاش القالب", "no_subpages": False, "limit": 1000},
    {"en": "Template talk (no subpages)", "ns": 11, "label": "نقاش القالب", "no_subpages": True, "limit": 1000},
    {"en": "TimedText", "ns": 710, "label": "نص زمني", "no_subpages": False, "limit": 1000},
    {"en": "TimedText talk", "ns": 711, "label": "نقاش النص الزمني", "no_subpages": False, "limit": 1000},
    {"en": "User", "ns": 2, "label": "مستخدم", "no_subpages": False, "limit": 1000},
    {"en": "User talk", "ns": 3, "label": "نقاش المستخدم", "no_subpages": False, "limit": 1000},
    {"en": "User talk (no subpages)", "ns": 3, "label": "نقاش المستخدم", "no_subpages": True, "limit": 2000},
    {"en": "Wikipedia", "ns": 4, "label": "ويكيبيديا", "no_subpages": False, "limit": 1000},
    {"en": "Wikipedia talk", "ns": 5, "label": "نقاش ويكيبيديا", "no_subpages": False, "limit": 1000},
    {"en": "Wikipedia talk (no subpages)", "ns": 5, "label": "نقاش ويكيبيديا", "no_subpages": True, "limit": 1000},
]


def decode(value):
    if value is None:
        return ""
    if isinstance(value, (bytes, bytearray)):
        return value.decode("utf-8")
    return str(value)


def build_query(entry):
    subpages_filter = " AND page_title NOT LIKE '%/%'" if entry["no_subpages"] else ""
    return (
        "SELECT page_title AS title, page_len AS size "
        "FROM page "
        f"WHERE page_namespace = {entry['ns']}{subpages_filter} "
        f"ORDER BY page_len DESC LIMIT {entry['limit']};"
    )


def build_page_title(entry):
    suffix = NO_SUBPAGES_SUFFIX if entry["no_subpages"] else ""
    return BASE_TITLE + entry["label"] + suffix


def build_stub_path():
    return STUB_PATH


def build_page_text(entry, table_body):
    file_reader = File()
    file_reader.set_stub_path(STUB_PATH)
    file_reader.get_file_content()
    return (
        file_reader.contents
        .replace("BOT_NAMESPACE_LABEL", entry["label"])
        .replace("BOT_TABLE_BODY", table_body)
    )


def build_columns(entry):
    ns = entry["ns"]

    def title_link(row, result, idx):
        title = decode(row["title"])
        label = title.replace("_", " ")
        # Leading colon keeps category/file namespace links inline in the table
        # instead of adding the report page to every listed category or embedding files.
        return f"[[:{{{{ns:{ns}}}}}:{title}|{label}]]"

    def page_size(row, result, idx):
        return str(int(row["size"]))

    return [
        (entry["label"], None, title_link),
        ("الحجم (بايت)", None, page_size),
    ]


def update_entry(entry, connection=None):
    database = Database()
    if connection is not None:
        database.connection = connection
    database.query = build_query(entry)
    database.get_content_from_database()

    tables = ArticleTables()
    tables.add_table(None, build_columns(entry))
    table_body = tables.tables[0].build_table(result=database.result)

    page = Page()
    page.page_name = build_page_title(entry)
    page.summary = f"بوت: تحديث الصفحات الطويلة في نطاق {entry['label']}"
    page.set_contents(build_page_text(entry, table_body))
    page.save_page()


def main(*args: str) -> int:
    # Saving 32 report pages sequentially does not need the default throttle.
    pywikibot.config.put_throttle = 0
    failures = []
    for entry in NAMESPACES:
        try:
            update_entry(entry)
            print(f"updated: {build_page_title(entry)}", flush=True)
        except Exception as exc:  # keep updating the remaining reports
            failures.append((build_page_title(entry), str(exc)))
            print(f"failed: {build_page_title(entry)}: {exc}", flush=True)
    if failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
