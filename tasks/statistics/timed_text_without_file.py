from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Timed Text without a corresponding File]].
# A TimedText page title maps to a File page title after stripping an optional
# leading "File:" and a trailing ".<lang>.srt" suffix.
query = r"""SELECT
    p.page_title AS page,
    REGEXP_REPLACE(
        REGEXP_REPLACE(p.page_title, '^[Ff]ile:', ''),
        '\\.[A-Za-z-]{2,5}\\.srt$',
        ''
    ) AS base
FROM page AS p
LEFT JOIN page AS f
    ON f.page_namespace = 6
    AND f.page_title = REGEXP_REPLACE(
        REGEXP_REPLACE(p.page_title, '^[Ff]ile:', ''),
        '\\.[A-Za-z-]{2,5}\\.srt$',
        ''
    )
WHERE p.page_namespace = 710
  AND f.page_id IS NULL
ORDER BY p.page_title
LIMIT 5000;"""
file_path = 'stub/timed_text_without_file.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/نصوص زمنية بلا ملف مطابق"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    title = decode(row['page'])
    label = title.replace('_', ' ')
    return f"[[نص زمني:{title}|{label}]]"


def file_link(row, result, idx):
    base = decode(row['base']).replace('_', ' ')
    return f"[[ملف:{base}|{base}]]"


columns = [
    ("صفحة النص الزمني", None, page_link),
    ("الملف المقابل", None, file_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
