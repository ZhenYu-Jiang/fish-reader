import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import book_manager as bm
from reader_widget import ReaderWidget
from PyQt5.QtWidgets import QApplication


class RegressionTests(unittest.TestCase):
    def test_headings_and_body(self):
        manager = bm.BookManager.__new__(bm.BookManager)
        chapters = manager.parse_chapters('第一章 开始\n正文提到了第二章\n第二章 继续\n后文')
        self.assertEqual([c['title'] for c in chapters], ['第一章 开始', '第二章 继续'])
        self.assertEqual(chapters[0]['content'], '正文提到了第二章')
        self.assertEqual(manager.parse_chapters('第一章 唯一\n正文')[0]['title'], '第一章 唯一')
        self.assertEqual(manager.parse_chapters(''), [])

    def test_progress_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.multiple(bm, BOOKS_DIR=folder, PROGRESS_FILE=os.path.join(folder, 'progress.json')):
                paths = [os.path.join(folder, name + '.txt') for name in ('a', 'b')]
                for path in paths:
                    with open(path, 'w', encoding='utf-8') as stream:
                        stream.write('第一章 开始\n内容\n第二章 继续\n内容')
                manager = bm.BookManager()
                book = manager.load_local_book(paths[0])
                book.current_chapter_index = 1
                manager.save_progress()
                manager.load_local_book(paths[1])
                manager = bm.BookManager()
                self.assertEqual(manager.recent_books[0].file_path, paths[1])
                self.assertEqual(manager.load_local_book(paths[0]).current_chapter_index, 1)
                manager = bm.BookManager()
                self.assertEqual(manager.recent_books[0].file_path, paths[0])

    def test_reading_controls(self):
        app = QApplication.instance() or QApplication([])
        reader = ReaderWidget()
        reader.resize(600, 400)
        reader.show()
        reader.set_chapters([{'title': '第一章', 'content': '正文内容\n' * 200},
                             {'title': '第二章', 'content': '结尾'}])
        app.processEvents()
        sb = reader.text_browser.verticalScrollBar()
        sb.setValue(sb.maximum())
        self.assertEqual(reader.current_chapter_index, 0)
        sb.setValue(sb.maximum() // 2)
        reader.set_font_size(24)
        self.assertAlmostEqual(sb.value() / sb.maximum(), 0.5, delta=0.02)
        self.assertEqual(reader.current_chapter_index, 0)
        reader.set_line_spacing(2)
        self.assertEqual(reader.text_browser.document().begin().blockFormat().lineHeight(), 200)
        reader.go_to_chapter(1)
        reader.toggle_auto_scroll()
        reader._auto_scroll_step()
        self.assertFalse(reader._auto_scroll_active)
        reader.close()

    def test_literal_html(self):
        app = QApplication.instance() or QApplication([])
        reader = ReaderWidget()
        reader.set_content('a <b>literal</b> & text')
        self.assertIn('<b>literal</b> & text', reader.text_browser.toPlainText())
        reader.close()


if __name__ == '__main__':
    unittest.main()
