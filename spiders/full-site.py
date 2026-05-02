# spiders/full_site.py
import scrapy
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor

DOMAIN = "creatus.com.bd"  # <-- change to target domain, e.g., "example.org"

class FullSiteSpider(CrawlSpider):
    name = "full_site"
    allowed_domains = [DOMAIN]
    start_urls = [f"https://{DOMAIN}/"]

    # Follow all in-domain links, skip binaries by default deny_extensions
    rules = (
        Rule(
            LinkExtractor(allow_domains=[DOMAIN]),
            callback="parse_page",
            follow=True,
        ),
    )

    custom_settings = {
        # Politeness and stability
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.5,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 0.5,
        "AUTOTHROTTLE_MAX_DELAY": 10.0,
        "CONCURRENT_REQUESTS": 8,
        # Output
        "FEEDS": {
            "pages.jsonl": {"format": "jsonlines", "encoding": "utf8", "overwrite": True}
        },
        "LOG_LEVEL": "INFO",
    }

    def parse_page(self, response):
        title = (response.css("title::text").get() or "").strip()
        text = " ".join(x.strip() for x in response.css("body ::text").getall() if x.strip())
        yield {"url": response.url, "title": title, "text": text}
