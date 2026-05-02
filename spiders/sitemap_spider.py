# spiders/sitemap_spider.py
import scrapy
from scrapy.spiders import SitemapSpider

class SiteMapSpider(SitemapSpider):
    name = "site_map"
    sitemap_urls = ["https://example.com/sitemap.xml"]  # can also discover from robots.txt

    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "AUTOTHROTTLE_ENABLED": True,
        "FEEDS": {"pages.jsonl": {"format": "jsonlines", "encoding": "utf8", "overwrite": True}},
    }

    def parse(self, response):
        title = (response.css("title::text").get() or "").strip()
        text = " ".join(x.strip() for x in response.css("body ::text").getall() if x.strip())
        yield {"url": response.url, "title": title, "text": text}
