from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Old deletion discussions]]
# to arwiki's Arabic deletion categories.
query = """SELECT
    p.page_namespace AS ns,
    p.page_title AS page,
    DATE_FORMAT(cl.cl_timestamp, '%Y-%m-%d %H:%i') AS timestamp,
    lt.lt_title AS category
FROM page AS p
JOIN categorylinks AS cl ON cl.cl_from = p.page_id
JOIN linktarget AS lt ON cl.cl_target_id = lt.lt_id
WHERE lt.lt_namespace = 14
  AND lt.lt_title IN (
      'صفحات_للحذف',
      'مقالات_للحذف',
      'قوالب_للحذف',
      'ملفات_للحذف',
      'تصنيفات_للحذف',
      'تحويلات_للحذف',
      'صفحات_متنوعة_للحذف',
      'صفحات_للنقل'
  )
  AND cl.cl_timestamp < DATE_SUB(NOW(), INTERVAL 30 DAY)
  AND NOT (p.page_namespace <> 0 AND lt.lt_title = 'صفحات_للحذف')
ORDER BY p.page_namespace, p.page_title
LIMIT 1000;"""
file_path = 'stub/old_deletion_discussions.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/نقاشات الحذف القديمة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def namespace_name(row, result, idx):
    return "{{ns:" + str(int(row['ns'])) + "}}"


def page_link(row, result, idx):
    ns = int(row['ns'])
    title = decode(row['page'])
    label = title.replace('_', ' ')
    if ns == 0:
        return f"[[{title}|{label}]]"
    return f"[[{{{{ns:{ns}}}}}:{title}|{label}]]"


def timestamp(row, result, idx):
    return decode(row['timestamp'])


def category_link(row, result, idx):
    category = decode(row['category'])
    label = category.replace('_', ' ')
    return f"[[:تصنيف:{category}|{label}]]"


columns = [
    ("النطاق", None, namespace_name),
    ("الصفحة", None, page_link),
    ("التاريخ", None, timestamp),
    ("التصنيف", None, category_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
