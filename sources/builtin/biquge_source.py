import re
import requests
from bs4 import BeautifulSoup
from sources.base_source import BookSource

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.biquge.com/",
}

TIMEOUT = 15


class BiqugeSource(BookSource):
    @property
    def name(self) -> str:
        return "笔趣阁"

    def search(self, keyword: str) -> list:
        results = []
        for url_base in ["https://www.biquge.com", "https://www.ibiquge.net"]:
            try:
                url = f"{url_base}/search.html?keyword={keyword}"
                resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
                resp.encoding = "utf-8"
                soup = BeautifulSoup(resp.text, "lxml")
                for item in soup.select(".result-item, .search-result li, .list-item"):
                    title_el = item.select_one("a")
                    if not title_el:
                        continue
                    title = title_el.get_text(strip=True)
                    href = title_el.get("href", "")
                    if not href.startswith("http"):
                        href = url_base + href
                    author_el = item.select_one(".author, span:last-child")
                    author = author_el.get_text(strip=True) if author_el else "未知"
                    results.append({
                        "title": title,
                        "author": author,
                        "url": href,
                        "source_obj": self,
                    })
                if results:
                    break
            except Exception:
                continue
        return results

    def get_chapters(self, book_url: str) -> list:
        try:
            resp = requests.get(book_url, headers=HEADERS, timeout=TIMEOUT)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")
            chapters = []
            for link in soup.select("#list a, .chapter-list a, .listmain a"):
                href = link.get("href", "")
                title = link.get_text(strip=True)
                if not href or not title:
                    continue
                if not href.startswith("http"):
                    base = book_url.rstrip("/")
                    if not href.startswith("/"):
                        base = base.rsplit("/", 1)[0]
                    href = base + "/" + href.lstrip("/")
                chapters.append({"title": title, "url": href})
            return chapters
        except Exception as e:
            print(f"[BiqugeSource] get_chapters error: {e}")
            return []

    def get_content(self, chapter_url: str) -> str:
        try:
            resp = requests.get(chapter_url, headers=HEADERS, timeout=TIMEOUT)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")

            # common content selectors for biquge-like sites
            for selector in ["#content", ".content", ".chapter-content",
                             "#chaptercontent", ".showtxt"]:
                el = soup.select_one(selector)
                if el:
                    text = el.get_text("\n", strip=True)
                    text = re.sub(r'\n{3,}', '\n\n', text)
                    return text.strip() or "内容获取失败"
            return "无法解析章节内容，请检查书源是否可用"
        except Exception as e:
            return f"获取内容失败: {e}"
