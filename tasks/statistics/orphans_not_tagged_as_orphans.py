from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Orphans not tagged as orphans]].
# Arabic category titles were taken from the interlanguage links of the enwiki
# categories:
#   Surnames -> ألقاب النسب
#   Given names -> أسماء شخصية
#   All set index articles -> جميع مقالات المجموعات المفهرسة
#   Redirects to Wiktionary -> تحويلات إلى ويكاموس
#   All orphaned articles -> جميع المقالات اليتيمة (tracking category of قالب:يتيمة)
# The remaining tracking categories have no Arabic equivalent and are harmless.
query = """WITH exclude_links_from (elf_id) AS (
  -- don't count links from pages in these two cats
  SELECT cl_from
  FROM categorylinks AS cl
  JOIN linktarget AS clt
    ON cl.cl_target_id = clt.lt_id
   AND clt.lt_namespace = 14
   AND clt.lt_title IN ('ألقاب_النسب', 'أسماء_شخصية')

  UNION DISTINCT

  -- don't count links from dab pages
  SELECT pp_page
  FROM page_props
  WHERE pp_propname = 'disambiguation'
)
SELECT
  art.page_title AS `Article`,
  (SELECT pp_value
   FROM page_props
   WHERE pp_page = art.page_id
     AND pp_propname = 'wikibase-shortdesc'
  ) AS `Short description`,
  DATE_FORMAT(log_timestamp, '%Y-%m-%d') AS `Created`
FROM logging
JOIN page AS art
  ON art.page_id = log_page
WHERE art.page_namespace = 0
  AND art.page_is_redirect = 0
  AND log_timestamp >= '0' -- for whatever reason, removing this currently nudges the optimizer to use log_times instead of the better log_type_time
  AND log_type = 'create'
  -- don't include orphans that are dab pages
  AND NOT EXISTS (
    SELECT 1
    FROM page_props AS dab
    WHERE dab.pp_page = art.page_id
      AND dab.pp_propname = 'disambiguation'
  )
  -- ...or that are in these cats (Arabic equivalents of the enwiki categories)
  AND NOT EXISTS (
    SELECT 1
    FROM categorylinks AS cl
    JOIN linktarget AS clt
      ON cl.cl_target_id = clt.lt_id
    WHERE cl.cl_from = art.page_id
      AND clt.lt_namespace = 14
      AND clt.lt_title IN (
        'ألقاب_النسب',
        'أسماء_شخصية',
        'جميع_مقالات_المجموعات_المفهرسة',
        'تحويلات_إلى_ويكاموس',
        'Redirects_to_Wikispecies',
        'Redirects_to_Wikiquote',
        'Redirects_to_Wikibooks',
        'Redirects_to_Wikisource',
        'Temporary_maintenance_holdings/RFD',
        'جميع_المقالات_اليتيمة'
      )
  )
  AND NOT EXISTS (
    SELECT 1
    FROM linktarget AS plt
    JOIN pagelinks AS pl
      ON pl.pl_target_id = plt.lt_id
    LEFT JOIN exclude_links_from
      ON elf_id = pl.pl_from
    WHERE plt.lt_namespace = 0
      AND plt.lt_title = art.page_title
      AND pl.pl_from_namespace = 0
      AND pl.pl_from <> art.page_id
      AND NOT EXISTS (
        SELECT 1
        FROM exclude_links_from
        WHERE elf_id = pl.pl_from
      )
  )
ORDER BY log_timestamp DESC
LIMIT 500;"""
file_path = 'stub/orphans_not_tagged_as_orphans.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/مقالات يتيمة غير موسومة"


def decode(value):
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return '' if value is None else str(value)


def article_link(row, result, index):
    return f"[[{decode(row['Article'])}]]"


def short_description(row, result, index):
    return decode(row['Short description'])


def created_date(row, result, index):
    return decode(row['Created'])


columns = [
    ("الرقم", None, index),
    ("المقالة", None, article_link),
    ("الوصف القصير", None, short_description),
    ("تاريخ الإنشاء", None, created_date),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
