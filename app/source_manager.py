import os
import sys
import importlib.util
import inspect
from typing import List, Dict, Optional

from sources.base_source import BookSource

# Support both development and PyInstaller packaged environments
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCES_DIR = os.path.join(BASE_DIR, "sources")
BUILTIN_DIR = os.path.join(SOURCES_DIR, "builtin")

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


class SourceManager:
    def __init__(self):
        self.sources: List[BookSource] = []
        self._discover_sources()

    def _discover_sources(self):
        search_dirs = [BUILTIN_DIR, SOURCES_DIR]
        for search_dir in search_dirs:
            if not os.path.isdir(search_dir):
                continue
            for fname in os.listdir(search_dir):
                if fname.startswith("_") or not fname.endswith(".py"):
                    continue
                try:
                    module_path = os.path.join(search_dir, fname)
                    spec = importlib.util.spec_from_file_location(
                        f"source_{fname[:-3]}", module_path
                    )
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        for name, obj in inspect.getmembers(module, inspect.isclass):
                            if (issubclass(obj, BookSource)
                                    and obj is not BookSource
                                    and not inspect.isabstract(obj)):
                                instance = obj()
                                self.sources.append(instance)
                except Exception as e:
                    print(f"Failed to load source {fname}: {e}")

    def search_all(self, keyword: str) -> List[Dict]:
        results = []
        for source in self.sources:
            try:
                books = source.search(keyword)
                for book in books:
                    book["source"] = source.name
                    book["source_obj"] = source
                results.extend(books)
            except Exception as e:
                print(f"Search error in {source.name}: {e}")
        return results

    def get_chapters(self, source: BookSource, book_url: str) -> List[Dict]:
        try:
            return source.get_chapters(book_url)
        except Exception as e:
            print(f"Chapter fetch error from {source.name}: {e}")
            return []

    def get_content(self, source: BookSource, chapter_url: str) -> str:
        try:
            return source.get_content(chapter_url)
        except Exception as e:
            print(f"Content fetch error from {source.name}: {e}")
            return ""
