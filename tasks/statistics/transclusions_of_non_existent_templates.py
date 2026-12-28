from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Transclusions of non-existent templates]].
# The excluded technical template titles below do not have Arabic equivalents on
# arwiki, so keeping them is harmless.
query = """SELECT lt.lt_title FROM templatelinks t
INNER JOIN linktarget lt
ON lt.lt_id = t.tl_target_id
LEFT JOIN page p
ON p.page_namespace = lt.lt_namespace AND p.page_title = lt.lt_title
INNER JOIN page p2
ON t.tl_from  = p2.page_id
WHERE p.page_title IS NULL AND lt.lt_namespace = 10 AND p2.page_content_model="wikitext"
AND p2.page_namespace != 2
AND p2.page_namespace != 118
AND  lt.lt_title NOT IN ('Country_data_Xanadu',
                    'Country_data_any,_New_York',
                    'Expansion_depth_limit_exceeded',
                    'Inflation/INVALID/dataset',
                    'Taxonomy/$1',
                    'Taxonomy/Error',
                    'Taxonomy/NonExistentTestTemplate')
GROUP BY 1
LIMIT 1000;"""
file_path = 'stub/transclusions_of_non_existent_templates.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير موجودة مستعملة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def template_link(row, result, index):
    title = decode(row['lt_title'])
    return f"[[قالب:{title}]]"


columns = [
    ("الرقم", None, index),
    ("القالب", None, template_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
