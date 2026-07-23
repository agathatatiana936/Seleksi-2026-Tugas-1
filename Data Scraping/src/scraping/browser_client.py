from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

from .config import ARCHIVE_HOST, SETTINGS
from .utils import (
    archive_identifier_from_url,
    clean_subjects,
    normalize_text,
)

class ScraperError(Exception):
    """Base exception"""


class InvalidPageError(ScraperError):
    """halaman akhir tidak valid"""


@dataclass(frozen=True)
class RenderResult:
    requested_url: str
    final_url: str
    page_title: str


class ArchiveBrowserClient:
    ITEM_SELECTORS = (
        ".item-ia a[href*='/details/']",
        "article a[href*='/details/']",
        "[data-identifier] a[href*='/details/']",
        "[data-id] a[href*='/details/']",
        ".tile a[href*='/details/']",
        "a[href*='/details/']",
    )

    def __init__(self, *, headless: bool = True, slow_mo_ms: int = 0) -> None:
        SETTINGS.validate()
        self.headless = headless
        self.slow_mo_ms = max(0, slow_mo_ms)
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self.page: Page | None = None

    def __enter__(self) -> "ArchiveBrowserClient":
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo_ms,
        )
        self._context = self._browser.new_context(
            user_agent=SETTINGS.user_agent,
            locale="en-US",
            viewport={"width": 1440, "height": 1000},
        )

        def route_handler(route: Any) -> None:
            if route.request.resource_type in {"media", "font", "image"}:
                route.abort()
            else:
                route.continue_()

        self._context.route("**/*", route_handler)
        self.page = self._context.new_page()
        self.page.set_default_timeout(
            SETTINGS.page_load_timeout_seconds * 1000
        )
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        if self._context is not None:
            self._context.close()
        if self._browser is not None:
            self._browser.close()
        if self._playwright is not None:
            self._playwright.stop()

    def open_collection(self, url: str) -> RenderResult:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi")

        try:
            response = self.page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=SETTINGS.page_load_timeout_seconds * 1000,
            )
        except PlaywrightTimeoutError as exc:
            raise ScraperError(
                "Timeout saat membuka collection. Jalankan dengan --headed "
                "untuk memeriksa halaman."
            ) from exc

        if response is None:
            raise ScraperError("Browser tidak menerima response halaman utama")
        if response.status in {401, 403, 429}:
            raise ScraperError(
                f"Internet Archive menolak request dengan HTTP {response.status}. "
                "Hentikan proses dan jangan mengakali pembatasan."
            )
        if response.status >= 400:
            raise ScraperError(
                f"Halaman collection menghasilkan HTTP {response.status}."
            )

        final_url = self.page.url
        parsed = urlparse(final_url)
        if parsed.scheme != "https" or parsed.netloc != ARCHIVE_HOST:
            raise InvalidPageError(
                f"Browser diarahkan ke domain tidak diharapkan: {final_url}"
            )
        if archive_identifier_from_url(final_url) is None:
            raise InvalidPageError(
                f"URL akhir bukan halaman /details/<identifier>: {final_url}"
            )

        self.page.wait_for_timeout(3500)
        title = normalize_text(self.page.title()) or ""
        blocked_markers = (
            "access denied",
            "too many requests",
            "verifying your browser",
            "checking your browser",
        )
        if any(marker in title.casefold() for marker in blocked_markers):
            raise InvalidPageError(
                f"Halaman data tidak diterima. Title: {title!r}"
            )

        return RenderResult(url, final_url, title)

    def _best_item_selector(self) -> str:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")

        best_selector = self.ITEM_SELECTORS[-1]
        best_count = -1
        for selector in self.ITEM_SELECTORS:
            try:
                count = self.page.locator(selector).count()
            except Exception:
                count = 0
            if count > best_count:
                best_count = count
                best_selector = selector
            if selector != self.ITEM_SELECTORS[-1] and count >= 5:
                return selector
        return best_selector

    def count_unique_item_urls(self, collection_identifier: str) -> int:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")
        selector = self._best_item_selector()
        hrefs = self.page.locator(selector).evaluate_all(
            "elements => elements.map(element => element.href || '')"
        )
        identifiers = {
            identifier
            for href in hrefs
            if (identifier := archive_identifier_from_url(str(href)))
            and identifier != collection_identifier
        }
        return len(identifiers)

    def scroll_until_loaded(
        self,
        *,
        collection_identifier: str,
        max_items: int,
        max_scrolls: int,
    ) -> dict[str, int]:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")

        stable_rounds = 0
        previous_count = -1
        performed_scrolls = 0
        for _ in range(max_scrolls):
            current_count = self.count_unique_item_urls(collection_identifier)
            if current_count >= max_items:
                break
            stable_rounds = stable_rounds + 1 if current_count == previous_count else 0
            if stable_rounds >= SETTINGS.max_stable_scroll_rounds:
                break
            previous_count = current_count
            performed_scrolls += 1
            self.page.mouse.wheel(0, 7000)
            self.page.keyboard.press("End")
            self.page.wait_for_timeout(
                int(SETTINGS.scroll_pause_seconds * 1000)
            )

        return {
            "scrolls_performed": performed_scrolls,
            "unique_item_links_visible": self.count_unique_item_urls(
                collection_identifier
            ),
        }

    def extract_collection_header(
        self,
        *,
        source_url: str,
        page_title: str,
    ) -> dict[str, Any]:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")

        collection_identifier = archive_identifier_from_url(source_url)
        if collection_identifier is None:
            raise InvalidPageError("Identifier collection tidak ditemukan.")

        payload = self.page.evaluate(
            """
            () => {
              const firstText = selectors => {
                for (const selector of selectors) {
                  const node = document.querySelector(selector);
                  const value = node?.innerText || node?.textContent || '';
                  if (value.trim()) return value.trim();
                }
                return '';
              };

              const subjectNodes = [
                ...document.querySelectorAll(
                  'a[href*="subject"], [itemprop="keywords"], ' +
                  '.subject a, .subjects a, .metadata-subject a'
                )
              ];

              return {
                heading: firstText(['h1', 'h2', '[slot="title"]']),
                description: firstText([
                  '[itemprop="description"]', '.collection-description',
                  '#descript', '.description', '.about-box'
                ]),
                subjects: subjectNodes.map(node =>
                  node.innerText || node.textContent || node.getAttribute('content') || ''
                ),
                body_text: document.body?.innerText || ''
              };
            }
            """
        )

        name = normalize_text(payload.get("heading"))
        if not name and page_title:
            name = normalize_text(page_title.split(":", 1)[0])
        if not name:
            name = collection_identifier

        body_text = normalize_text(payload.get("body_text")) or ""
        reported_count = None
        import re
        count_match = re.search(
            r"\b([\d,]+)\s+(?:items?|results?)\b",
            body_text,
            flags=re.I,
        )
        if count_match:
            reported_count = int(count_match.group(1).replace(",", ""))

        return {
            "collection_identifier": collection_identifier,
            "collection_name": name,
            "page_title": page_title,
            "description": normalize_text(payload.get("description")),
            "subjects": clean_subjects(payload.get("subjects") or []),
            "reported_item_count": reported_count,
            "source_url": source_url,
        }

    def extract_item_cards(self, *, collection_identifier: str, max_items: int,) -> list[dict[str, Any]]:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")

        selector = self._best_item_selector()
        locator = self.page.locator(selector)
        count = locator.count()
        records_by_identifier: dict[str, dict[str, Any]] = {}

        javascript = r"""
        element => {
          const card = element.closest(
            '.item-ia, article, li, [data-identifier], [data-id], ' +
            '.tile, .results-item, .item'
          ) || element.parentElement?.parentElement || element.parentElement || element;

          const firstText = selectors => {
            for (const selector of selectors) {
              const node = card.querySelector(selector);
              const value = node?.innerText || node?.textContent || node?.getAttribute('content') || '';
              if (value.trim()) return value.trim();
            }
            return '';
          };
          const allText = selectors => {
            const values = [];
            for (const selector of selectors) {
              for (const node of card.querySelectorAll(selector)) {
                const value = node.innerText || node.textContent || node.getAttribute('content') || '';
                if (value.trim()) values.push(value.trim());
              }
            }
            return [...new Set(values)];
          };
          const attrs = {};
          for (const attr of card.attributes || []) attrs[attr.name] = attr.value;
          const image = card.querySelector('img');
          const rawText = card.innerText || card.textContent || '';

          return {
            href: element.href || '',
            anchor_text: element.innerText || element.textContent || '',
            title_attribute: element.getAttribute('title') || '',
            aria_label: element.getAttribute('aria-label') || '',
            heading_text: firstText(['h1','h2','h3','h4','.title','.ttl','[itemprop="name"]']),
            creator_text: firstText([
              '[itemprop="creator"]','.creator','.byv','.byline',
              '.item-creator','[data-creator]'
            ]),
            media_type_text: firstText([
              '[data-mediatype]','.mediatype','.media-type','.format',
              '[itemprop="encodingFormat"]'
            ]),
            upload_date_text: firstText([
              'time','[itemprop="datePublished"]','.date','.pubdate','.upload-date'
            ]),
            statistics_text: allText([
              '[class*="view"]','[class*="favorite"]','[class*="favourite"]',
              '[class*="review"]','[class*="download"]','.stat','.stats'
            ]).join(' | '),
            subjects: allText([
              '[itemprop="keywords"]','.subject a','.subjects a','.tag','.tags a'
            ]),
            image_alt: image ? (image.getAttribute('alt') || '') : '',
            image_src: image ? (image.currentSrc || image.src || image.getAttribute('src') || '') : '',
            card_attributes: attrs,
            raw_card_text: rawText,
            raw_lines: rawText.split(/\n+/).map(value => value.trim()).filter(Boolean)
          };
        }
        """

        for index in range(count):
            if len(records_by_identifier) >= max_items:
                break
            try:
                payload = locator.nth(index).evaluate(javascript)
            except Exception:
                continue

            href = normalize_text(payload.get("href"))
            identifier = archive_identifier_from_url(href or "")
            if not identifier or identifier == collection_identifier:
                continue

            title_candidates = (
                payload.get("heading_text"),
                payload.get("title_attribute"),
                payload.get("aria_label"),
                payload.get("anchor_text"),
                payload.get("image_alt"),
            )
            title = next(
                (
                    normalize_text(candidate)
                    for candidate in title_candidates
                    if normalize_text(candidate)
                ),
                None,
            )
            raw_card_text = normalize_text(payload.get("raw_card_text"))
            if title is None and raw_card_text:
                title = normalize_text(raw_card_text.split("  ", 1)[0])
            if title is None or title.casefold() in {
                "details", "download", "favorite", "share", "internet archive"
            }:
                continue

            attrs = payload.get("card_attributes") or {}
            record = {
                "archive_identifier": identifier,
                "title": title,
                "item_url": href,
                "thumbnail_url": normalize_text(payload.get("image_src")),
                "displayed_creator_text": normalize_text(payload.get("creator_text")),
                "media_type_text": normalize_text(payload.get("media_type_text")),
                "upload_date_text": normalize_text(payload.get("upload_date_text")),
                "statistics_text": normalize_text(payload.get("statistics_text")),
                "subjects": clean_subjects(payload.get("subjects") or []),
                "card_attributes": attrs,
                "raw_card_text": raw_card_text,
                "raw_lines": payload.get("raw_lines") or [],
                "page_position": index + 1,
                "extraction_selector": selector,
            }

            existing = records_by_identifier.get(identifier)
            if existing is None:
                records_by_identifier[identifier] = record
            else:
                if len(record["title"]) > len(existing["title"]):
                    existing["title"] = record["title"]
                for field in (
                    "displayed_creator_text", "media_type_text",
                    "upload_date_text", "statistics_text", "raw_card_text"
                ):
                    if not existing.get(field) and record.get(field):
                        existing[field] = record[field]
                existing["subjects"] = clean_subjects(
                    [*(existing.get("subjects") or []), *(record.get("subjects") or [])]
                )
                existing["page_position"] = min(
                    existing["page_position"], record["page_position"]
                )

        records = list(records_by_identifier.values())
        records.sort(key=lambda item: item["page_position"])
        return records[:max_items]

    def rendered_html(self) -> str:
        if self.page is None:
            raise RuntimeError("Browser belum diinisialisasi.")
        return self.page.content()
