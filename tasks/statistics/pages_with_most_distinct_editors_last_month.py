from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Pages with the most distinct editors in the last month]].
# Enwiki used {{Namespace name|ns}} in SQL; here the namespace id is returned
# and rendered with MediaWiki's localized {{ns:<id>}} parser function.
query = """SELECT
    rc_namespace AS ns,
    rc_title AS page_title,
    COUNT(DISTINCT rc_actor) AS recent_distinct_authors
FROM recentchanges
WHERE rc_timestamp >= DATE_FORMAT(DATE_SUB(NOW(), INTERVAL 30 DAY), '%Y%m%d%H%i%S')
  AND rc_namespace != 14
GROUP BY rc_namespace, rc_title
ORDER BY recent_distinct_authors DESC, rc_title ASC
LIMIT 1000;"""
file_path = 'stub/pages_with_most_distinct_editors_last_month.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/الصفحات الأكثر محررين مختلفين في الشهر الماضي"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, index):
    namespace = int(row['ns'])
    title = decode(row['page_title'])
    if namespace == 0:
        return f"[[{title}]]"
    return f"[[{{{{ns:{namespace}}}}}:{title}]]"


def distinct_authors(row, result, index):
    return str(int(row['recent_distinct_authors']))


columns = [
    ("الرقم", None, index),
    ("الصفحة", None, page_link),
    ("عدد المحررين المختلفين", None, distinct_authors),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
