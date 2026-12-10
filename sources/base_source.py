from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class BookSource(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def search(self, keyword: str) -> List[Dict]:
        pass

    @abstractmethod
    def get_chapters(self, book_url: str) -> List[Dict]:
        pass

    @abstractmethod
    def get_content(self, chapter_url: str) -> str:
        pass
