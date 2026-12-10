import os
import tempfile
import unittest
from unittest.mock import patch
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QPoint, QPointF
from PyQt5.QtGui import QWheelEvent
from PyQt5.QtTest import QTest
from app import book_manager as bm
from app.main_window import MainWindow

class StealthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_toggle_scroll_keyboard_and_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.multiple(bm, BOOKS_DIR=folder, CONFIG_FILE=os.path.join(folder, "config.json"), PROGRESS_FILE=os.path.join(folder, "progress.json")), patch.object(MainWindow, "_setup_tray", lambda self: None):
                w = MainWindow()
                try:
                    w.show()
                    w.activateWindow()
                    w.reader.set_chapters([{"title": "第一章", "content": "测试正文\n" * 200}])
                    w._toggle_toc()
                    self.app.processEvents()
                    for theme in ("default", "word", "notepad", "code", "transparent"):
                        w._apply_theme(theme)
                        self.assertFalse(w.control_panel.isHidden())
                    w._apply_theme("word")
                    w.font_size_combo.setCurrentText("24")
                    self.assertEqual(w.reader._font_size, 24)
                    w.opacity_slider.setValue(80)
                    self.assertAlmostEqual(w._config["window_opacity"], 0.8)
                    w.btn_always_top.setChecked(True)
                    self.assertTrue(w.windowFlags() & Qt.WindowStaysOnTopHint)
                    w.activateWindow()
                    w.toggle_stealth()
                    self.app.processEvents()
                    self.assertTrue(w.control_panel.isHidden())
                    self.assertFalse(w.reader.text_browser.testAttribute(Qt.WA_TransparentForMouseEvents))
                    self.assertTrue(w.chapter_list.isHidden())
                    viewport = w.reader.text_browser.viewport()
                    point = viewport.rect().center()
                    target = QApplication.widgetAt(viewport.mapToGlobal(point))
                    self.assertIs(target, viewport)
                    sb = w.reader.text_browser.verticalScrollBar()
                    sb.setValue(0)
                    wheel = QWheelEvent(QPointF(point), QPointF(viewport.mapToGlobal(point)), QPoint(), QPoint(0, -120), Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False)
                    QApplication.sendEvent(target, wheel)
                    self.assertGreater(sb.value(), 0)
                    before = sb.value()
                    QTest.keyClick(QApplication.focusWidget(), Qt.Key_Down)
                    self.assertGreater(sb.value(), before)
                    QTest.keyClick(QApplication.focusWidget(), Qt.Key_Escape)
                    self.app.processEvents()
                    self.assertFalse(w._stealth)
                    self.assertFalse(w.control_panel.isHidden())
                    self.assertFalse(w.chapter_list.isHidden())
                    w.toggle_stealth()
                    w._apply_theme("code")
                    self.assertTrue(w._title_bar.isHidden())
                    self.assertFalse(w.reader.text_browser.testAttribute(Qt.WA_TransparentForMouseEvents))
                finally:
                    w.close()

if __name__ == "__main__":
    unittest.main()
