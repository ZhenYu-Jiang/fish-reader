import os
import re
import json
from typing import List, Dict, Optional, Tuple

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
BOOKS_DIR = os.path.join(CONFIG_DIR, "books")
PROGRESS_FILE = os.path.join(CONFIG_DIR, "progress.json")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "font_family": "Noto Serif SC",
    "font_size": 17,
    "font_color": "#2d2924",
    "bg_color": "#fcf9f5",
    "window_opacity": 1.0,
    "window_width": 820,
    "window_height": 640,
    "always_on_top": False,
    "stealth_mode": False,
    "theme": "default",
    "line_spacing": 1.8,
    "auto_scroll_speed": 3,
}

CHAPTER_PATTERNS = [
    re.compile(r'第[零一二三四五六七八九十百千万\d]+[章回节部]'),
    re.compile(r'Chapter\s*\d+', re.IGNORECASE),
    re.compile(r'^\s*\d+[、.．]\s*.+'),
]


class Book:
    def __init__(self, title: str = "", author: str = "", file_path: str = ""):
        self.title = title
        self.author = author
        self.file_path = file_path
        self.chapters: List[Dict] = []
        self.current_chapter_index = 0
        self.current_position = 0
        self.source = "local"
        self.book_url = ""
        self.total_chapters = 0

    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "author": self.author,
            "file_path": self.file_path,
            "current_chapter_index": self.current_chapter_index,
            "current_position": self.current_position,
            "source": self.source,
            "book_url": self.book_url,
            "total_chapters": len(self.chapters),
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Book":
        book = cls(data.get("title", ""), data.get("author", ""), data.get("file_path", ""))
        book.current_chapter_index = data.get("current_chapter_index", 0)
        book.current_position = data.get("current_position", 0)
        book.source = data.get("source", "local")
        book.book_url = data.get("book_url", "")
        return book


class BookManager:
    def __init__(self):
        self.current_book: Optional[Book] = None
        self.recent_books: List[Book] = []
        os.makedirs(BOOKS_DIR, exist_ok=True)
        self.load_progress()

    def detect_encoding(self, file_path: str) -> str:
        encodings = ["utf-8", "gbk", "gb2312", "gb18030", "big5", "utf-16"]
        for enc in encodings:
            try:
                with open(file_path, "r", encoding=enc) as f:
                    f.read(1024)
                return enc
            except (UnicodeDecodeError, UnicodeError):
                continue
        return "utf-8"

    def load_local_book(self, file_path: str) -> Book:
        encoding = self.detect_encoding(file_path)
        with open(file_path, "r", encoding=encoding, errors="replace") as f:
            content = f.read()

        title = os.path.splitext(os.path.basename(file_path))[0]
        book = Book(title=title, file_path=file_path)
        book.chapters = self.parse_chapters(content)
        book.total_chapters = len(book.chapters)
        for recent in self.recent_books:
            if recent.file_path == file_path:
                book.current_chapter_index = max(0, min(
                    recent.current_chapter_index, len(book.chapters) - 1))
                break
        self.current_book = book
        self._add_recent(book)
        self.save_progress()
        return book

    def parse_chapters(self, content: str) -> List[Dict]:
        lines = content.split("\n")
        chapters = []
        current_title = "序章"
        current_content = []

        found_heading = False
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                current_content.append(line)
                continue

            is_chapter = False
            for pattern in CHAPTER_PATTERNS:
                if len(stripped) <= 50 and pattern.match(stripped):
                    is_chapter = True
                    break

            if is_chapter:
                if found_heading or "\n".join(current_content).strip():
                    chapters.append({
                        "title": current_title,
                        "content": "\n".join(current_content),
                    })
                found_heading = True
                current_title = stripped[:50]
                current_content = []
            else:
                current_content.append(line)

        if current_content or found_heading:
            chapters.append({
                "title": current_title,
                "content": "\n".join(current_content),
            })

        if not found_heading:
            chapters = []
            chunk_size = max(50, len(lines) // 20)
            for i in range(0, len(lines), chunk_size):
                chunk = "\n".join(lines[i:i + chunk_size])
                if chunk.strip():
                    chapters.append({
                        "title": f"第{len(chapters) + 1}节",
                        "content": chunk,
                    })

        return chapters

    def get_chapter_content(self, index: int) -> str:
        if not self.current_book or not self.current_book.chapters:
            return ""
        if 0 <= index < len(self.current_book.chapters):
            self.current_book.current_chapter_index = index
            return self.current_book.chapters[index]["content"]
        return ""

    def next_chapter(self) -> Optional[str]:
        if not self.current_book:
            return None
        idx = self.current_book.current_chapter_index + 1
        if idx < len(self.current_book.chapters):
            return self.get_chapter_content(idx)
        return None

    def prev_chapter(self) -> Optional[str]:
        if not self.current_book:
            return None
        idx = self.current_book.current_chapter_index - 1
        if idx >= 0:
            return self.get_chapter_content(idx)
        return None

    def save_progress(self):
        if not self.current_book:
            return
        data = {}
        if os.path.exists(PROGRESS_FILE):
            try:
                with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, IOError):
                data = {}
        key = self.current_book.file_path or self.current_book.title
        data.pop(key, None)
        data = {key: self.current_book.to_dict(), **data}
        try:
            with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    def load_progress(self):
        if os.path.exists(PROGRESS_FILE):
            try:
                with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for key, val in data.items():
                    book = Book.from_dict(val)
                    self.recent_books.append(book)
            except (json.JSONDecodeError, IOError):
                pass

    def _add_recent(self, book: Book):
        self.recent_books = [b for b in self.recent_books
                            if b.file_path != book.file_path]
        self.recent_books.insert(0, book)
        self.recent_books = self.recent_books[:20]

    def load_config(self) -> Dict:
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                return {**DEFAULT_CONFIG, **cfg}
            except (json.JSONDecodeError, IOError):
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self, config: Dict):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except IOError:
            pass
