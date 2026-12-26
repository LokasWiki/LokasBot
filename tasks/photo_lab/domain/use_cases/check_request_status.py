"""
Use case for checking the status of photo requests.

A request is considered ready for archiving when its request subpage
contains one of the completion markers used in the photo workshop:

* the "منظور" template (this section is reviewed, can be archived)
* the "تم" / "نفذ" templates (done)
* the "لم يتم" / "لم ينفذ" templates (not done)
* the "وضع طلب" template with a final status (0 / مرفوض / 1 / مقبول)
"""

import logging
import re
from typing import List

import wikitextparser as wtp

from tasks.photo_lab.domain.entities.photo_request import PhotoRequest
from tasks.photo_lab.domain.repositories.wiki_repository import WikiRepository


class CheckRequestStatus:
    """
    Use case for checking request statuses.

    This class checks each photo request page to see if it contains
    a completion marker, marking it as ready for archiving.
    """

    # Constants
    PERSPECTIVE_TEMPLATE = "منظور"

    # Templates that indicate the request is finished (including redirects)
    DONE_TEMPLATES = (
        "منظور",
        "تم",
        "نفذ",
        "لم يتم",
        "لم ينفذ",
    )

    # Template holding the request status and the values meaning "final"
    STATUS_TEMPLATE = "وضع طلب"
    DONE_STATUS_VALUES = {
        "0", "مرفوض",
        "1", "مقبول",
        "تم", "لم يتم",
    }

    # Values meaning the request is still being worked on
    IN_PROGRESS_STATUS_VALUES = {
        "3", "ينفذ", "جاري", "جار",
        "6", "مؤجل",
        "انتظار",
    }

    _COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

    def __init__(self, wiki_repository: WikiRepository):
        """
        Initialize the use case.

        Args:
            wiki_repository: Repository for wiki operations
        """
        self.wiki_repository = wiki_repository
        self.logger = logging.getLogger(__name__)

    def execute(self, requests: List[PhotoRequest]) -> List[PhotoRequest]:
        """
        Check the status of all requests and mark those ready for archiving.

        Args:
            requests: List of PhotoRequest entities to check

        Returns:
            The same list with has_perspective updated
        """
        self.logger.info(f"Checking status of {len(requests)} requests")

        for request in requests:
            try:
                marker = self._find_completion_marker(request)
                if marker:
                    request.mark_as_archivable()
                    self.logger.info(
                        f"Request '{request.page_name}' is finished "
                        f"(marker: {marker}), ready for archive"
                    )
                else:
                    self.logger.debug(
                        f"Request '{request.page_name}' has no completion marker"
                    )

            except Exception as e:
                self.logger.error(f"Failed to check request '{request.page_name}': {str(e)}")
                # Continue with other requests even if one fails
                continue

        ready_count = sum(1 for r in requests if r.is_ready_for_archive())
        self.logger.info(f"Found {ready_count} requests ready for archiving")

        return requests

    def _find_completion_marker(self, request: PhotoRequest) -> str:
        """
        Find the completion marker of a single request page.

        Args:
            request: The PhotoRequest to check

        Returns:
            The marker found (e.g. "منظور", "تم", "وضع طلب=1"), or an empty
            string if the request is not finished yet.
        """
        self.logger.debug(f"Checking request page: {request.request_page_title}")

        # Check if the request page exists
        if not self.wiki_repository.page_exists(request.request_page_title):
            self.logger.warning(f"Request page does not exist: {request.request_page_title}")
            return ""

        content = self.wiki_repository.get_request_page_content(request.request_page_title)
        if content:
            return self._find_marker_in_content(content)

        # Fallback to the template API (e.g. for simplified repository mocks)
        for template_name in self.DONE_TEMPLATES:
            if self.wiki_repository.has_template(
                request.request_page_title, template_name
            ):
                return template_name

        return ""

    def _find_marker_in_content(self, content: str) -> str:
        """
        Parse the request page wikitext and look for a completion marker.

        Args:
            content: The wikitext of the request page

        Returns:
            The marker found, or an empty string
        """
        if not content:
            return ""

        # Ignore commented-out markup (e.g. instructions left in the page)
        cleaned = self._COMMENT_RE.sub("", content)

        try:
            parsed = wtp.parse(cleaned)
        except Exception as e:
            self.logger.warning(f"Could not parse request page content: {str(e)}")
            return ""

        done_marker = ""
        in_progress_status = ""

        for template in parsed.templates:
            name = template.name.strip()

            # {{منظور}} is the explicit "this section can be archived" marker
            # and always wins.
            if name == self.PERSPECTIVE_TEMPLATE:
                return self.PERSPECTIVE_TEMPLATE

            if name == self.STATUS_TEMPLATE:
                status = self._extract_status_value(template)
                if status in self.DONE_STATUS_VALUES:
                    done_marker = done_marker or f"{self.STATUS_TEMPLATE}={status}"
                elif status in self.IN_PROGRESS_STATUS_VALUES:
                    in_progress_status = status
                continue

            if name in self.DONE_TEMPLATES and not done_marker:
                done_marker = name

        # A request explicitly marked as "in progress" ({{وضع طلب|ينفذ}} ...)
        # must not be archived, even if a {{تم}}/{{نفذ}} appears in the
        # discussion (e.g. for one part of the request only).
        if in_progress_status:
            self.logger.debug(
                f"Request still in progress (status: {in_progress_status}), "
                "skipping archive"
            )
            return ""

        return done_marker

    @staticmethod
    def _extract_status_value(template) -> str:
        """
        Extract the value of the first argument of a template.

        Args:
            template: The parsed template

        Returns:
            The stripped value, or an empty string
        """
        for arg in template.arguments:
            # Positional argument (e.g. {{وضع طلب|1}})
            if arg.positional:
                return str(arg.value).strip()
            # Explicitly named first parameter (e.g. {{وضع طلب|1=مقبول}})
            if str(arg.name).strip() == "1":
                return str(arg.value).strip()
        return ""

    def _check_request(self, request: PhotoRequest) -> bool:
        """
        Check if a single request is ready for archiving.

        Args:
            request: The PhotoRequest to check

        Returns:
            True if the request page has a completion marker
        """
        return bool(self._find_completion_marker(request))

    def get_archivable_requests(self, requests: List[PhotoRequest]) -> List[PhotoRequest]:
        """
        Filter and return only requests that are ready for archiving.

        Args:
            requests: List of PhotoRequest entities

        Returns:
            List of requests that have a completion marker
        """
        return [r for r in requests if r.is_ready_for_archive()]
