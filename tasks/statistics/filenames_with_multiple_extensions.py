from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Filenames with multiple extensions]].
# Matches files whose name ends with a known extension immediately preceded by
# another extension token (with a dot, underscore, space or hyphen boundary).
query = r"""SELECT page_title AS page
FROM page
WHERE page_namespace = 6
  AND LOWER(page_title) REGEXP '(^|[._ -])(gif|jpg|jpeg|png|svg|tif|tiff|mid|midi|webp|bmp|ogg|ogv|oga|wav|flac|opus|mp3|mp4|webm|pdf)\\.(gif|jpg|jpeg|png|svg|tif|tiff|mid|midi|webp|bmp|ogg|ogv|oga|wav|flac|opus|mp3|mp4|webm|pdf)$'
ORDER BY page_title
LIMIT 5000;"""
file_path = 'stub/filenames_with_multiple_extensions.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/أسماء ملفات متعددة الامتدادات"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def file_link(row, result, idx):
    title = decode(row['page'])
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
