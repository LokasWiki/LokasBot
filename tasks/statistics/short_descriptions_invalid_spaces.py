from tasks.statistics.module import UpdatePage, ArticleTables

# Ported from enwiki [[Wikipedia:Database reports/Short descriptions containing invalid space characters]].
query = r"""SELECT
    page_title AS page,
    REGEXP_REPLACE(
        REGEXP_REPLACE(
            REGEXP_REPLACE(CONVERT(pp_value USING utf8mb4), '\\x{00a0}', '&amp;nbsp;'),
            '\\x{2009}', '&amp;thinsp;'
        ),
        '(?! )[[:space:]]', '&amp;othersp;'
    ) AS short_description
FROM page_props
JOIN page ON pp_page = page_id AND page_namespace = 0
WHERE pp_propname = 'wikibase-shortdesc'
  AND CONVERT(pp_value USING utf8mb4) REGEXP '(?! )[[:space:]]'
ORDER BY page_title
LIMIT 1000;"""
file_path = 'stub/short_descriptions_invalid_spaces.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/أوصاف قصيرة تحتوي على مسافات غير صالحة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    title = decode(row['page'])
    return f"[[{title}]]"


def short_description(row, result, idx):
    value = decode(row['short_description'])
    return value.replace('{{', '&#123;&#123;')


columns = [
    ("العنوان", None, page_link),
    ("الوصف القصير", None, short_description),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
