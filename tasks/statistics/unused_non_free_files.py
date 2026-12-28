from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Unused non-free files]]
# to arwiki's Arabic tracking category names.
query = """SELECT img.page_title AS file
FROM categorylinks AS c1
JOIN linktarget AS lt1 ON c1.cl_target_id = lt1.lt_id
JOIN page AS img ON img.page_id = c1.cl_from
LEFT JOIN categorylinks AS c2 ON c2.cl_from = c1.cl_from
  AND EXISTS (
      SELECT 1 FROM linktarget
      WHERE lt_id = c2.cl_target_id
        AND lt_title = 'ملفات_غير_حرة_يتيمة'
  )
WHERE img.page_namespace = 6
  AND lt1.lt_title = 'جميع_الملفات_غير_الحرة'
  AND c2.cl_from IS NULL
  AND NOT EXISTS (
      SELECT 1
      FROM imagelinks
      JOIN linktarget ON lt_id = il_target_id
      WHERE lt_namespace = img.page_namespace
        AND lt_title = img.page_title
        AND il_from_namespace = 0
  )
  AND img.page_is_redirect = 0
  AND NOT EXISTS (
      SELECT 1
      FROM redirect
      JOIN page AS rdr ON rdr.page_id = rd_from
      JOIN linktarget ON lt_namespace = rdr.page_namespace AND lt_title = rdr.page_title
      JOIN imagelinks ON il_target_id = lt_id AND il_from_namespace = 0
      WHERE rd_namespace = 6
        AND rd_title = img.page_title
        AND rdr.page_namespace = 6
  )
ORDER BY img.page_title ASC
LIMIT 2000;"""
file_path = 'stub/unused_non_free_files.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/ملفات غير حرة غير مستخدمة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def file_link(row, result, idx):
    title = decode(row['file'])
    label = title.replace('_', ' ')
    return f"[[:ملف:{title}|{label}]]"


columns = [
    ("الملف", None, file_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
