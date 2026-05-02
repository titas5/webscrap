# spiders/js_spider.py (minimal)
import scrapy

class JSPageSpider(scrapy.Spider):
    name = "js_pages"
    start_urls = ["https://example.com/needs-js"]

    custom_settings = {"ROBOTSTXT_OBEY": True, "FEEDS": {"pages.jsonl": {"format": "jsonlines"}}}

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={"playwright": True}, callback=self.parse)

    def parse(self, response):
        title = (response.css("title::text").get() or "").strip()
        text = " ".join(x.strip() for x in response.css("body ::text").getall() if x.strip())
        yield {"url": response.url, "title": title, "text": text}
