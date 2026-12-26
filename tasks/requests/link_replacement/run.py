import re

import pywikibot
from sqlalchemy import select
from sqlalchemy.orm import Session

from tasks.requests.core.database.engine import engine
from tasks.requests.core.database.models import Request, Status, Page
from tasks.requests.core.save_guard import is_permanent_save_error, skip_reason

# Create an instance of the RequestsPage class
site = pywikibot.Site()

type_of_request = 2

try:
    session = Session(engine)

    stmt = select(Request).join(Page).filter(Request.status == Status.RECEIVED, Page.status == Status.PENDING,
                                             Request.request_type == type_of_request).group_by(Request).limit(100)

    for request in session.scalars(stmt):

        page_title = request.from_title
        page_new_title = request.to_title

        pages = session.query(Page).filter(Page.request == request, Page.status == Status.PENDING).order_by(
            Page.namespace.desc()).limit(100).all()

        for page in pages:
            try:
                p = pywikibot.Page(site, page.page_name)
                if not p.exists():
                    print(f"Page '{page.page_name}' does not exist. Skipping...")
                    page.status = Status.COMPLETED
                    session.commit()
                    continue
                reason = skip_reason(p, site)
                if reason:
                    print(f"Skipping '{p.title()}': {reason}")
                    page.status = Status.COMPLETED
                    page.extra = f"skipped: {reason}"
                    session.commit()
                    continue
                print(p.title())
                text = str(p.text)
                reg_str = r"\[\[(" + re.escape(page_title) + r")(\|(?:.*?))?\]\]"
                link_list = re.findall(reg_str, text)
                # if link_list:
                for r in link_list:
                    r_link = r[0]
                    r_title = r[1]
                    if r_title == '':
                        r_title = "|" + r_link
                    old_link = "[[" + r[0] + r[1] + "]]"
                    new_link = "[[" + page_new_title + r_title + "]]"
                    text = text.replace(old_link, new_link)

                p.text = text
                p.save(
                    summary="بوت:[[ويكيبيديا:طلبات استبدال الوصلات]] استبدال [[" + page_title + "]] ب [[" + page_new_title + "]]")

                page.status = Status.COMPLETED
                session.commit()
            except Exception as e:
                print(f"An error occurred where save : {e}")
                session.rollback()
                if is_permanent_save_error(e):
                    print(f"Skipping permanently failed page: {page.page_name}")
                    page.status = Status.COMPLETED
                    page.extra = f"skipped: {str(e).splitlines()[0][:200]}"
                    session.commit()

except Exception as e:
    print(f"An error occurred: {e}")
