from sources.base_source import BookSource


class ExampleSource(BookSource):
    @property
    def name(self) -> str:
        return "示例源"

    def search(self, keyword: str) -> list:
        return [{
            "title": f"搜索结果: {keyword}",
            "author": "示例作者",
            "url": f"demo://book/{keyword}",
        }]

    def get_chapters(self, book_url: str) -> list:
        return [
            {"title": f"第一章", "url": f"{book_url}/ch1"},
            {"title": f"第二章", "url": f"{book_url}/ch2"},
            {"title": f"第三章", "url": f"{book_url}/ch3"},
        ]

    def get_content(self, chapter_url: str) -> str:
        return (
            "这是示例源返回的内容。\n\n"
            "要使用真实的在线书源，请将书源插件放在 sources/ 或 sources/builtin/ 目录下。\n\n"
            "书源插件需要继承 BookSource 并实现 search(), get_chapters(), get_content() 三个方法。\n\n"
            f"当前章节: {chapter_url}"
        )
