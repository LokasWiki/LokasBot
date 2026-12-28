from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Bizarrely subnested userpages]].
query = """SELECT
 page_namespace AS ns,
 page_title AS title,
 LENGTH(page_title) AS `title length`,
 page_len AS size,
 ROUND (
  (
    CHAR_LENGTH(page_title)
      - CHAR_LENGTH( REPLACE ( page_title, "/", "") )
    ) / CHAR_LENGTH("/")
  ) AS count
FROM page
WHERE page_namespace IN (2, 3)
AND ROUND (
  (
    CHAR_LENGTH(page_title)
      - CHAR_LENGTH( REPLACE ( page_title, "/", "") )
    ) / CHAR_LENGTH("/")
  ) > 7
ORDER BY count DESC
LIMIT 500;"""
file_path = 'stub/bizarrely_subnested_userpages.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/صفحات مستخدمين متداخلة بشكل غريب"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def namespace_name(row, result, index):
    return "{{ns:" + str(int(row['ns'])) + "}}"


def title_link(row, result, index):
    ns = int(row['ns'])
    title = decode(row['title'])
    label = title.replace('_', ' ')
    return f"[[{{{{ns:{ns}}}}}:{title}|{label}]]"


def title_length(row, result, index):
    return str(int(row['title length']))


def page_size(row, result, index):
    return str(int(row['size']))


def slash_count(row, result, index):
    return str(int(float(row['count'])))


columns = [
    ("النطاق", None, namespace_name),
    ("العنوان", None, title_link),
    ("طول العنوان", None, title_length),
    ("الحجم", None, page_size),
    ("عدد الشرطات المائلة", None, slash_count),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
