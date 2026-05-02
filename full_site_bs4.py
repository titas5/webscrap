# full_site_bs4.py
import re
import time
import json
import queue
import signal
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin, urldefrag
import urllib.robotparser as robotparser

USER_AGENT = "SiteCrawler/1.0 (+bot@example)"
TIMEOUT = 15
DEFAULT_DELAY = 0.5
MAX_PAGES = 10000  # set None for no cap

def normalize_url(base, href):
    if not href:
        return None
    absolute = urljoin(base, href)
    absolute, _ = urldefrag(absolute)  # remove fragments
    return absolute

def same_domain(url, root_netloc):
    return urlparse(url).netloc == root_netloc

def is_probably_binary(url):
    return re.search(r"\.(pdf|jpg|jpeg|png|gif|svg|webp|zip|rar|7z|mp4|mp3|avi|mov|wmv)(\?|$)", url, re.I)

def main(start_url):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    root = start_url.rstrip("/")
    root_netloc = urlparse(root).netloc

    # robots.txt
    rp = robotparser.RobotFileParser()
    rp.set_url(urljoin(root, "/robots.txt"))
    try:
        rp.read()
    except Exception:
        logging.warning("robots.txt not readable; proceeding cautiously")

    crawl_delay = rp.crawl_delay(USER_AGENT) or rp.crawl_delay("*") or DEFAULT_DELAY

    headers = {"User-Agent": USER_AGENT}
    q = queue.Queue()
    q.put(root)
    seen = set([root])

    out = open("pages.jsonl", "w", encoding="utf-8")

    stop = False
    def handle_sigint(signum, frame):
        nonlocal stop
        stop = True
    signal.signal(signal.SIGINT, handle_sigint)

    count = 0
    session = requests.Session()
    session.headers.update(headers)

    while not q.empty() and not stop:
        url = q.get()
        if not rp.can_fetch(USER_AGENT, url):
            logging.info(f"Disallowed by robots.txt: {url}")
            continue
        if is_probably_binary(url):
            continue

        try:
            resp = session.get(url, timeout=TIMEOUT)
        except Exception as e:
            logging.warning(f"Request failed: {url} ({e})")
            continue
        if resp.status_code >= 400:
            logging.warning(f"HTTP {resp.status_code}: {url}")
            continue

        soup = BeautifulSoup(resp.content, "lxml")
        title = (soup.title.string.strip() if soup.title and soup.title.string else "")
        text = " ".join(t.strip() for t in soup.select("body").stripped_strings) if soup.select("body") else ""

        out.write(json.dumps({"url": url, "title": title, "text": text}, ensure_ascii=False) + "\n")
        count += 1
        logging.info(f"[{count}] {url}")

        if MAX_PAGES and count >= MAX_PAGES:
            logging.info("Reached MAX_PAGES cap")
            break

        # enqueue new links
        for a in soup.find_all("a", href=True):
            nxt = normalize_url(url, a["href"])
            if not nxt:
                continue
            if nxt in seen:
                continue
            if not same_domain(nxt, root_netloc):
                continue
            if is_probably_binary(nxt):
                continue
            if not rp.can_fetch(USER_AGENT, nxt):
                continue
            seen.add(nxt)
            q.put(nxt)

        time.sleep(crawl_delay)

    out.close()
    logging.info("Done.")

if __name__ == "__main__":
    # Example: python full_site_bs4.py
    main("https://creatus.com.bd/")
