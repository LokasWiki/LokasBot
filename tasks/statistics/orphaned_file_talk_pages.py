from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Orphaned file talk pages]].
query = """SELECT
    p.page_title AS page,
    p.page_len AS size
FROM page AS p
LEFT JOIN page AS f
    ON f.page_namespace = 6
    AND f.page_title = p.page_title
WHERE p.page_namespace = 7
  AND f.page_id IS NULL
ORDER BY p.page_title
LIMIT 5000;"""
file_path = 'stub/orphaned_file_talk_pages.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش ملفات يتيمة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    title = decode(row['page'])
    label = title.replace('_', ' ')
    return f"[[نقاش الملف:{title}|{label}]]"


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
