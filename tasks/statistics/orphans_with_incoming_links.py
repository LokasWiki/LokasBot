from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Orphans with incoming links]].
# Uses the Arabic-linked tracking category for All orphaned articles.
query = """SELECT
    p.page_title AS page,
    COUNT(link.pl_from) AS count
  FROM
    page p
    INNER JOIN categorylinks c ON p.page_id = c.cl_from
    INNER JOIN linktarget ltC ON c.cl_target_id = ltC.lt_id
    AND ltC.lt_namespace = 14
    AND ltC.lt_title = 'جميع_المقالات_اليتيمة'
    INNER JOIN linktarget lt ON p.page_title = lt.lt_title
    AND p.page_namespace = lt.lt_namespace
    INNER JOIN pagelinks link ON link.pl_target_id = lt.lt_id
    INNER JOIN page p2 ON p2.page_id = link.pl_from
    LEFT JOIN page_props pp ON pp.pp_page = p2.page_id
      AND pp.pp_propname = 'disambiguation'
  WHERE
    link.pl_from_namespace = 0
    AND p2.page_is_redirect = 0
    AND pp.pp_page IS NULL
  GROUP BY
    p.page_title
  HAVING
    COUNT(link.pl_from) > 2
  ORDER BY
    COUNT(link.pl_from) DESC,
    p.page_title ASC
  LIMIT 500;"""
file_path = 'stub/orphans_with_incoming_links.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/مقالات يتيمة لها وصلات واردة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def article_link(row, result, index):
    return f"[[{decode(row['page'])}]]"


def incoming_links_count(row, result, index):
    return str(int(row['count']))


columns = [
    ("المقالة", None, article_link),
    ("عدد الوصلات الواردة", None, incoming_links_count),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
