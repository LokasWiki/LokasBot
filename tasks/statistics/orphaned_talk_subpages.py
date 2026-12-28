from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Orphaned talk subpages]].
# The exclusion template on arwiki is [[قالب:G8-exempt]] (linked via langlinks),
# so its linktarget title is the same: G8-exempt.
query = """SELECT
  pg1.page_namespace,
  pg1.page_title AS `Page`
FROM
  page AS pg1
WHERE
  pg1.page_title LIKE '%/%'
  AND pg1.page_namespace IN (1, 5, 7, 9, 11, 13, 15, 101, 119, 127, 711, 829, 1729)
  -- root page, same namespace
  AND NOT EXISTS (
    SELECT
      1
    FROM
      page AS pg2
    WHERE
      pg2.page_namespace = pg1.page_namespace
      AND pg2.page_title = SUBSTRING_INDEX(pg1.page_title, '/', 1)
  )
  -- same page, subject namespace
  AND NOT EXISTS (
    SELECT
      1
    FROM
      page AS pg3
    WHERE
      pg3.page_namespace = pg1.page_namespace - 1
      AND pg3.page_title = pg1.page_title
  )
  -- root page, subject namespace
  AND NOT EXISTS (
    SELECT
      1
    FROM
      page AS pg4
    WHERE
      pg4.page_namespace = pg1.page_namespace - 1
      AND pg4.page_title = SUBSTRING_INDEX(pg1.page_title, '/', 1)
  )
  -- G8-exempt tag on arwiki: قالب:G8-exempt
  AND NOT EXISTS (
    SELECT
      1
    FROM
      templatelinks
    JOIN linktarget ON tl_target_id = lt_id
    WHERE
      tl_from = pg1.page_id
      AND lt_namespace = 10
      AND lt_title = 'G8-exempt'
  )
  -- immediate parent page, same namespace
  AND NOT EXISTS (
    SELECT
      1
    FROM
      page AS pg5
    WHERE
      pg5.page_namespace = pg1.page_namespace
      AND pg5.page_title = LEFT(
        pg1.page_title,
        LENGTH(pg1.page_title) - INSTR(REVERSE(pg1.page_title), '/')
      )
  )
ORDER BY
  pg1.page_namespace ASC,
  pg1.page_title ASC;"""
file_path = 'stub/orphaned_talk_subpages.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش فرعية بلا صفحة أصلية"


def page_with_namespace(row, result, index):
    namespace = "{{ns:" + str(row['page_namespace']) + "}}"
    title = str(row['page_title'], 'utf-8')
    return f"[[{namespace}:{title}]]"


columns = [
    ("الرقم", None, index),
    ("الصفحة", None, page_with_namespace),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
