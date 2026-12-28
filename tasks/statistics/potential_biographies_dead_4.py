from datetime import datetime, timezone

from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Potential biographies of dead people (4)]]
# for arwiki's Arabic birth/death category names.


def build_query(current_year=None):
    if current_year is None:
        current_year = datetime.now(timezone.utc).year
    start_year = current_year - 200
    end_year = current_year - 100
    categories = [f"مواليد_{year}" for year in range(start_year, end_year)]
    categories += [
        f"مواليد_عقد_{decade}"
        for decade in range((start_year // 10) * 10, end_year + 1, 10)
    ]
    categories.append(f"مواليد_القرن_{(current_year - 101) // 100}")
    in_list = ", ".join(f"'{category}'" for category in categories)
    return f"""SELECT
    p.page_title AS biography,
    lt.lt_title AS birth_cat
FROM linktarget AS lt
JOIN categorylinks AS cl ON cl.cl_target_id = lt.lt_id
JOIN page AS p ON p.page_id = cl.cl_from AND p.page_namespace = 0
WHERE lt.lt_namespace = 14
  AND lt.lt_title IN ({in_list})
  AND NOT EXISTS (
      SELECT 1
      FROM categorylinks AS cl2
      JOIN linktarget AS lt2 ON cl2.cl_target_id = lt2.lt_id
      WHERE cl2.cl_from = p.page_id
        AND lt2.lt_namespace = 14
        AND lt2.lt_title LIKE 'وفيات_%'
  )
ORDER BY lt.lt_title, p.page_title
LIMIT 2000;"""


query = build_query()
file_path = 'stub/potential_biographies_dead_4.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/سير ذاتية محتملة لأشخاص متوفين (4)"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def biography_link(row, result, idx):
    title = decode(row['biography'])
    return f"[[{title}]]"


def birth_category_link(row, result, idx):
    category = decode(row['birth_cat'])
    label = category.replace('_', ' ')
    return f"[[:تصنيف:{category}|{label}]]"


columns = [
    ("السيرة الذاتية", None, biography_link),
    ("تصنيف الميلاد", None, birth_category_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
