from tasks.statistics.module import UpdatePage, ArticleTables, index

# Adapted from enwiki [[Wikipedia:Database reports/Broken WikiProject templates]].
# arwiki WikiProject templates use the Arabic prefix "مشروع_ويكي"; enwiki's
# {{dbr link|1=...}} output is replaced by a direct template link formatter.
query = """SELECT
  lt_title AS `Template`,
  COUNT(*) AS `Transclusions`
FROM
  templatelinks
  JOIN linktarget ON tl_target_id = lt_id
  LEFT JOIN page AS p2 ON lt_namespace = p2.page_namespace
  AND lt_title = p2.page_title
WHERE
  lt_namespace = 10
  AND lt_title LIKE 'مشروع_ويكي%'
  AND lt_title NOT LIKE '%/importance'
  AND lt_title NOT LIKE '%/class'
  AND lt_title NOT LIKE '%/الأهمية'
  AND lt_title NOT LIKE '%/الصنف'
  AND p2.page_id IS NULL
GROUP BY
  lt_title
ORDER BY
  Transclusions DESC,
  lt_title ASC;"""
file_path = 'stub/broken_wikiproject_templates.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/قوالب مشروع ويكي المكسورة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def template_link(row, result, index):
    return f"[[قالب:{decode(row['Template'])}]]"


def transclusions_count(row, result, index):
    return str(int(row['Transclusions']))


columns = [
    ("القالب", None, template_link),
    ("عدد التضمينات", None, transclusions_count),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
