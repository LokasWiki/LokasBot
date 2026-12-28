from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Userpages with ".com" in their titles]].
# Refined: require a TLD boundary ("/%.tld" or "/%.tld/%") instead of the
# enwiki patterns like "%/%.co%" that also matched files such as *.config.json.
_TLDS = (
    'com', 'net', 'org', 'biz', 'jp', 'de', 'uk', 'fr',
    'br', 'ca', 'au', 'in', 'info', 'ly', 'co', 'us',
)
_TLD_CONDITIONS = "\n    OR ".join(
    f"(page_title LIKE '%/%.{tld}' OR page_title LIKE '%/%.{tld}/%')"
    for tld in _TLDS
)
query = f"""SELECT page_title AS title,
       LENGTH(page_title) AS `title length`,
       page_len AS size
FROM page
WHERE page_namespace = 2
  AND page_title NOT LIKE 'COIBot%'
  AND (
    {_TLD_CONDITIONS}
  )
ORDER BY page_len ASC;"""
file_path = 'stub/userpages_with_domain_in_titles.txt'
page_name = 'ويكيبيديا:تقارير قاعدة البيانات/صفحات مستخدمين تحتوي ".com" في عناوينها'


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def userpage_link(row, result, index):
    title = decode(row['title'])
    return f"[[مستخدم:{title}]]"


def title_length(row, result, index):
    return str(int(row['title length']))


def page_size(row, result, index):
    return str(int(row['size']))


columns = [
    ("العنوان", None, userpage_link),
    ("طول العنوان", None, title_length),
    ("الحجم", None, page_size),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
