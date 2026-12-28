from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Unusually large user talk pages]].
# Threshold: 1,000,000 bytes (1 MB); excludes IP talk pages and subpages.
MIN_BYTES = 1000000
query = f"""SELECT page_title AS page, page_len AS size
FROM page
WHERE page_namespace = 3
  AND page_title NOT LIKE '%/%'
  AND page_len >= {MIN_BYTES}
  AND NOT (page_title REGEXP '^[0-9]{{1,3}}(\\\\.[0-9]{{1,3}}){{3}}$')
  AND page_title NOT REGEXP '^[0-9A-Fa-f:]*:[0-9A-Fa-f:]*:[0-9A-Fa-f:]*$'
ORDER BY page_len DESC, page_title
LIMIT 5000;"""
file_path = 'stub/unusually_large_user_talk_pages.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش مستخدمين كبيرة بشكل غير معتاد"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    title = decode(row['page'])
    label = title.replace('_', ' ')
    return f"[[نقاش المستخدم:{title}|{label}]]"


def size_value(row, result, idx):
    return str(int(row['size']))


columns = [
    ("صفحة النقاش", None, page_link),
    ("الحجم (بايت)", None, size_value),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
