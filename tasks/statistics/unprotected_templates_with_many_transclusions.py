"""Unprotected templates with many transclusions.

The report used to aggregate the entire templatelinks table, which is far too
slow on arwiki (>30s).  We instead use MediaWiki's cached
Special:MostLinkedTemplates QueryPage as a candidate prefilter and validate
existence/protection against page and page_restrictions, which are fast
indexed lookups.
"""
import pywikibot

from tasks.statistics.module import ArticleTables, Database, File, Page, index as row_number

MIN_TRANSCLUSIONS = 500
CANDIDATE_FLOOR = 400
MAX_API_RESULTS = 5000

PAGE_NAME = "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير محمية كثيرة التضمين"
STUB_PATH = "stub/unprotected_templates_with_many_transclusions.txt"

EXISTING_TEMPLATE_QUERY = """SELECT page_title AS title
FROM page
WHERE page_namespace = 10"""

PROTECTED_TEMPLATE_QUERY = """SELECT DISTINCT p.page_title AS title
FROM page AS p
JOIN page_restrictions AS pr ON pr.pr_page = p.page_id
WHERE p.page_namespace = 10
  AND pr.pr_type = 'edit'
  AND pr.pr_level = 'sysop'"""


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def normalize_template_title(api_title):
    title = api_title
    if title.startswith('قالب:'):
        title = title[len('قالب:'):]
    elif title.startswith('Template:'):
        title = title[len('Template:'):]
    return title.replace(' ', '_')


def fetch_api_templates(site, floor=CANDIDATE_FLOOR, max_results=MAX_API_RESULTS):
    """Fetch template-namespace candidates from cached Mostlinkedtemplates."""
    results = []
    offset = 0
    while offset < max_results:
        data = site.simple_request(
            action='query',
            list='querypage',
            qppage='Mostlinkedtemplates',
            qplimit=500,
            qpoffset=offset,
        ).submit()
        batch = data.get('query', {}).get('querypage', {}).get('results', [])
        if not batch:
            break
        for item in batch:
            if item.get('ns') != 10:
                continue
            value = int(item.get('value', 0))
            if value >= floor:
                results.append({'title': item.get('title', ''), 'count': value})
        if int(batch[-1].get('value', 0)) < floor:
            break
        cont = data.get('continue')
        if not cont:
            break
        offset = cont.get('qpoffset', offset + len(batch))
    return results


def fetch_titles(query):
    database = Database()
    database.query = query
    database.get_content_from_database()
    return {decode(row['title']) for row in database.result}


def build_report_rows(candidates, existing_templates, protected_templates, minimum=MIN_TRANSCLUSIONS):
    seen = {}
    for item in candidates:
        count = int(item.get('count', 0))
        if count <= minimum:
            continue
        title = normalize_template_title(item.get('title', ''))
        if title not in existing_templates:
            continue
        if title in protected_templates:
            continue
        if count > seen.get(title, 0):
            seen[title] = count
    rows = [{'title': title, 'count': count} for title, count in seen.items()]
    rows.sort(key=lambda row: (-row['count'], row['title']))
    return rows


def template_link(row, result, idx):
    title = decode(row['title'])
    label = title.replace('_', ' ')
    return f"[[قالب:{title}|{label}]]"


def transclusion_count(row, result, idx):
    return str(int(row['count']))


columns = [
    ("رقم", None, row_number),
    ("القالب", None, template_link),
    ("عدد التضمينات", None, transclusion_count),
]


def build_page_text(rows):
    tables = ArticleTables()
    tables.add_table(None, columns)
    table_body = tables.tables[0].build_table(result=rows)

    file_reader = File()
    file_reader.set_stub_path(STUB_PATH)
    file_reader.get_file_content()
    return file_reader.contents.replace("BOT_TABLE_BODY", table_body)


def save_report(rows):
    page = Page()
    page.page_name = PAGE_NAME
    page.summary = "بوت: تحديث تقرير القوالب غير المحمية كثيرة التضمين"
    page.set_contents(build_page_text(rows))
    page.save_page()


def main(*args: str) -> int:
    pywikibot.config.put_throttle = 0
    site = pywikibot.Site('ar', 'wikipedia')
    candidates = fetch_api_templates(site)
    existing_templates = fetch_titles(EXISTING_TEMPLATE_QUERY)
    protected_templates = fetch_titles(PROTECTED_TEMPLATE_QUERY)
    rows = build_report_rows(candidates, existing_templates, protected_templates)
    save_report(rows)
    print(f"saved {PAGE_NAME} with {len(rows)} rows", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
