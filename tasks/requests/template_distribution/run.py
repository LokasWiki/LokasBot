import traceback

import pywikibot
from sqlalchemy import select
from sqlalchemy.orm import Session

from core.utils.helpers import prepare_str
from tasks.requests.core.database.engine import engine
from tasks.requests.core.database.models import Request, Status, Page
from tasks.requests.core.save_guard import is_permanent_save_error, skip_reason

# Create an instance of the RequestsPage class
site = pywikibot.Site()

type_of_request = 3

try:
    session = Session(engine)

    stmt = select(Request).join(Page).filter(Request.status == Status.RECEIVED, Page.status == Status.PENDING,
                                             Request.request_type == type_of_request).group_by(Request).limit(100)

    for request in session.scalars(stmt):

        pages = session.query(Page).filter(Page.request == request, Page.status == Status.PENDING).order_by(
            Page.namespace.desc()).limit(100).all()

        for page in pages:
            try:
                link = pywikibot.Page(site, page.page_name)
                if link.exists() and link.namespace() == 0:
                    reason = skip_reason(link, site)
                    if reason:
                        print(f"Skipping '{link.title()}': {reason}")
                        page.status = Status.COMPLETED
                        page.extra = f"skipped: {reason}"
                        session.commit()
                        continue
                    template_found = False
                    for tpl in link.templates(content=False):
                        tpl_title = prepare_str(tpl.title())
                        page_title = prepare_str(request.from_name)
                        if tpl_title == page_title:
                            template_found = True
                            break
                    print(link.title())
                    if not template_found:
                        if 'extra' in request.__dict__ and "أعلى" in str(request.__dict__['extra']):
                            template_name = "{{" + request.from_title + "}}"
                            text = template_name + '\n' + link.text
                        else:
                            template_name = "{{" + request.from_title + "}}"
                            text = link.text
                            portal_template = '{{شريط بوابات'
                            stub_template = '{{بذرة'
                            category_template = '[[تصنيف:'
                            if portal_template in text:
                                text = text.replace(portal_template, template_name + '\n' + portal_template, 1)
                            elif stub_template in text:
                                text = text.replace(stub_template, template_name + '\n' + stub_template, 1)
                            elif category_template in text:
                                text = text.replace(category_template, template_name + '\n' + category_template, 1)
                            else:
                                text = text + '\n' + template_name
                        if text != link.text:
                            link.text = text
                            link.save("بوت:توزيع قالب")

                page.status = Status.COMPLETED
                session.commit()
            except Exception as e:
                print(f"An error occurred where save : {e}")
                just_the_string = traceback.format_exc()
                print(just_the_string)
                session.rollback()
                if is_permanent_save_error(e):
                    print(f"Skipping permanently failed page: {page.page_name}")
                    page.status = Status.COMPLETED
                    page.extra = f"skipped: {str(e).splitlines()[0][:200]}"
                    session.commit()

except Exception as e:
    print(f"An error occurred: {e}")
