"""Active editing streaks for users and mainspace articles.

Optimized version of the enwiki streak reports.  Instead of aggregating all
revisions of the last year for every actor, candidates are narrowed down by
intersecting actors active on sampled days of the window.  Any user with a
365-day streak must edit on every sampled day, so no valid result is missed.
Only candidates are verified against the full window, and streaks are then
extended backwards in 730-day chunks.
"""
from datetime import datetime, timedelta, timezone

import pymysql
import pywikibot
from pywikibot import config as _config

from tasks.statistics.module import ArticleTables, File, Page

PAGE_NAME_USER = "ويكيبيديا:تقارير قاعدة البيانات/أطول السلاسل النشطة لتعديل المستخدمين"
PAGE_NAME_ARTICLE = "ويكيبيديا:تقارير قاعدة البيانات/أطول السلاسل النشطة لتعديل المقالات"
STUB_USER = "stub/longest_active_user_editing_streaks.txt"
STUB_ARTICLE = "stub/longest_active_user_article_editing_streaks.txt"

WINDOW_DAYS = 365
MIN_STREAK = 365
SAMPLE_COUNT = 21
CHUNK_DAYS = 730
MAX_STATEMENT_TIME = 15

SAMPLE_OFFSETS = sorted({round(i * (WINDOW_DAYS - 1) / (SAMPLE_COUNT - 1)) for i in range(SAMPLE_COUNT)})


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def ts_boundary(day):
    return day.strftime('%Y%m%d') + '000000'


def date_key(day):
    return day.strftime('%Y%m%d')


def build_sample_dates(start_date):
    return [start_date + timedelta(days=offset) for offset in SAMPLE_OFFSETS]


def extend_streak(fetch_dates, start_date, base_days, chunk_days=CHUNK_DAYS):
    """Walk backwards from start_date-1, fetching dates in chunks."""
    cursor = start_date - timedelta(days=1)
    total = base_days
    earliest = start_date
    while True:
        chunk_start = cursor - timedelta(days=chunk_days - 1)
        present = set(fetch_dates(chunk_start, cursor + timedelta(days=1)))
        current = cursor
        while current >= chunk_start and date_key(current) in present:
            total += 1
            earliest = current
            current -= timedelta(days=1)
        if current >= chunk_start:
            break
        cursor = chunk_start - timedelta(days=1)
    return total, earliest


def connect():
    return pymysql.connect(
        host=_config.db_hostname_format.format("arwiki"),
        read_default_file=_config.db_connect_file,
        database=_config.db_name_format.format("arwiki"),
        charset='utf8mb4',
        port=_config.db_port,
        cursorclass=pymysql.cursors.DictCursor,
    )


def _space_join(mainspace):
    return " JOIN page p ON p.page_id = r.rev_page AND p.page_namespace = 0" if mainspace else ""


def fetch_actors_on_day(cursor, day, mainspace=False):
    cursor.execute(
        "SELECT DISTINCT r.rev_actor AS actor_id FROM revision_userindex r"
        + _space_join(mainspace)
        + " WHERE r.rev_timestamp >= %s AND r.rev_timestamp < %s",
        (ts_boundary(day), ts_boundary(day + timedelta(days=1))),
    )
    return {row['actor_id'] for row in cursor.fetchall()}


def candidate_actor_ids(cursor, start_date):
    candidates = None
    for day in build_sample_dates(start_date):
        actors = fetch_actors_on_day(cursor, day, mainspace=False)
        candidates = actors if candidates is None else candidates & actors
        if not candidates:
            return set()
    return candidates or set()


def fetch_year_eligible_actors(cursor, actor_ids, start_date, end_date, mainspace=False):
    if not actor_ids:
        return []
    ids = ",".join(str(int(actor_id)) for actor_id in sorted(actor_ids))
    cursor.execute(
        "SELECT r.rev_actor AS actor_id, COUNT(DISTINCT LEFT(r.rev_timestamp, 8)) AS days "
        "FROM revision_userindex r"
        + _space_join(mainspace)
        + f" WHERE r.rev_actor IN ({ids})"
        " AND r.rev_timestamp >= %s AND r.rev_timestamp < %s"
        " GROUP BY r.rev_actor"
        " HAVING days >= %s"
        " ORDER BY days DESC",
        (ts_boundary(start_date), ts_boundary(end_date), MIN_STREAK),
    )
    return cursor.fetchall()


def fetch_actor_names(cursor, actor_ids):
    if not actor_ids:
        return {}
    ids = ",".join(str(int(actor_id)) for actor_id in sorted(actor_ids))
    cursor.execute(
        f"SELECT actor_id, actor_name FROM actor_revision WHERE actor_id IN ({ids})"
    )
    return {row['actor_id']: decode(row['actor_name']) for row in cursor.fetchall()}


def fetch_actor_dates(cursor, actor_id, start_date, end_date, mainspace=False):
    cursor.execute(
        "SELECT DISTINCT LEFT(r.rev_timestamp, 8) AS day "
        "FROM revision_userindex r"
        + _space_join(mainspace)
        + " WHERE r.rev_actor = %s AND r.rev_timestamp >= %s AND r.rev_timestamp < %s",
        (int(actor_id), ts_boundary(start_date), ts_boundary(end_date)),
    )
    return [decode(row['day']) for row in cursor.fetchall()]


def collect_rows(cursor, start_date, end_date, allspace_eligible=None, mainspace=False):
    if allspace_eligible is None:
        candidates = candidate_actor_ids(cursor, start_date)
        eligible = fetch_year_eligible_actors(
            cursor, candidates, start_date, end_date, mainspace=mainspace
        )
    else:
        eligible = fetch_year_eligible_actors(
            cursor, allspace_eligible, start_date, end_date, mainspace=True
        )
    eligible_ids = {row['actor_id'] for row in eligible}
    names = fetch_actor_names(cursor, eligible_ids)
    rows = []
    for row in eligible:
        actor_id = row['actor_id']
        days, earliest = extend_streak(
            lambda lower, upper: fetch_actor_dates(
                cursor, actor_id, lower, upper, mainspace=mainspace
            ),
            start_date,
            int(row['days']),
        )
        rows.append({
            'actor_id': actor_id,
            'actor_name': names.get(actor_id, str(actor_id)),
            'days': days,
            'start': earliest,
        })
    rows.sort(key=lambda item: (-item['days'], item['actor_name']))
    return rows


def user_link(row, result, idx):
    name = decode(row['actor_name'])
    return f"[[مستخدم:{name}]]"


def days_value(row, result, idx):
    return str(int(row['days']))


def start_value(row, result, idx):
    return row['start'].strftime('%Y-%m-%d')


columns = [
    ("المستخدم", None, user_link),
    ("الأيام المتتالية", None, days_value),
    ("بداية السلسلة", None, start_value),
]


def build_page_text(rows, stub_path):
    tables = ArticleTables()
    tables.add_table(None, columns)
    table_body = tables.tables[0].build_table(result=rows)

    file_reader = File()
    file_reader.set_stub_path(stub_path)
    file_reader.get_file_content()
    return file_reader.contents.replace("BOT_TABLE_BODY", table_body)


def save_report(rows, stub_path, page_name, summary):
    page = Page()
    page.page_name = page_name
    page.summary = summary
    page.set_contents(build_page_text(rows, stub_path))
    page.save_page()


def run(today=None):
    if today is None:
        today = datetime.now(timezone.utc).date()
    start_date = today - timedelta(days=WINDOW_DAYS)
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"SET SESSION max_statement_time = {MAX_STATEMENT_TIME}")
            user_rows = collect_rows(cursor, start_date, today, mainspace=False)
            eligible_allspace = {row['actor_id'] for row in user_rows}
            article_rows = collect_rows(
                cursor, start_date, today,
                allspace_eligible=eligible_allspace,
                mainspace=True,
            )
    finally:
        connection.close()
    save_report(
        user_rows,
        STUB_USER,
        PAGE_NAME_USER,
        "بوت: تحديث تقرير أطول السلاسل النشطة لتعديل المستخدمين",
    )
    save_report(
        article_rows,
        STUB_ARTICLE,
        PAGE_NAME_ARTICLE,
        "بوت: تحديث تقرير أطول السلاسل النشطة لتعديل المقالات",
    )
    print(f"user streak rows: {len(user_rows)}, article streak rows: {len(article_rows)}", flush=True)
    return user_rows, article_rows


def main(*args):
    pywikibot.config.put_throttle = 0
    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
