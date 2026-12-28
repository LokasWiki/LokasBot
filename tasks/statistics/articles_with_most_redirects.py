from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Articles with the most redirects]].
query = """SELECT
  rd_title AS `Article`,
  COUNT(*) AS `Redirects count`
FROM
  page
JOIN
  redirect
  ON rd_from = page_id
WHERE
  page_namespace = 0
  AND rd_namespace = 0
GROUP BY rd_namespace, rd_title
ORDER BY COUNT(*) DESC
FETCH FIRST 1500 ROWS WITH TIES;"""
file_path = 'stub/articles_with_most_redirects.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/المقالات الأكثر تحويلات"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def article_link(row, result, index):
    return f"[[{decode(row['Article'])}]]"


def redirects_count(row, result, index):
    return str(row['Redirects count'])


columns = [
    ("الرقم", None, index),
    ("المقالة", None, article_link),
    ("عدد التحويلات", None, redirects_count),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
