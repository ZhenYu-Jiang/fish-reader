from html import escape
from contextlib import contextmanager
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QTextBrowser,
                             QPushButton, QSlider, QLabel, QScrollBar,
                             QFrame, QSizePolicy, QListWidget, QListWidgetItem,
                             QToolButton, QLineEdit)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QTextCursor, QTextBlockFormat

# Forest theme colors
RD_DARK = "#2b2825"
RD_MUTED = "#7a7368"
RD_ACCENT = "#4a7c59"
RD_ACCENT_LIGHT = "#e8f0e6"
RD_BORDER = "#d9d4c9"
RD_SURFACE = "#f5f2eb"


class ChapterList(QWidget):
    chapter_selected = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(200)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索章节...")
        self.search_box.textChanged.connect(self._filter)
        self.search_box.setStyleSheet(f"""
            QLineEdit {{ background: {RD_SURFACE}; color: {RD_DARK}; border: none;
                         border-bottom: 1px solid {RD_BORDER};
                         padding: 8px 12px; font-size: 12px; }}
        """)
        layout.addWidget(self.search_box)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet(f"""
            QListWidget {{ background: {RD_SURFACE}; color: {RD_DARK}; border: none;
                           font-size: 13px; }}
            QListWidget::item {{ padding: 7px 12px; border-bottom: 1px solid {RD_BORDER}; }}
            QListWidget::item:hover {{ background: {RD_ACCENT_LIGHT}; }}
            QListWidget::item:selected {{ background: {RD_ACCENT}; color: white; }}
        """)
        self.list_widget.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.list_widget)

    def _on_item_clicked(self, item):
        self.chapter_selected.emit(item.data(Qt.UserRole))

    def _filter(self, text):
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setHidden(bool(text) and text.lower() not in item.text().lower())

    def set_chapters(self, chapters):
        self.search_box.clear()
        self.list_widget.clear()
        for i, ch in enumerate(chapters):
            item = QListWidgetItem(ch.get("title", f"第{i+1}节"))
            item.setData(Qt.UserRole, i)
            self.list_widget.addItem(item)

    def highlight(self, index):
        if 0 <= index < self.list_widget.count():
            self.list_widget.blockSignals(True)
            self.list_widget.setCurrentRow(index)
            self.list_widget.scrollToItem(
                self.list_widget.item(index),
                QListWidget.PositionAtCenter
            )
            self.list_widget.blockSignals(False)


class ReaderWidget(QWidget):
    chapter_changed = pyqtSignal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._chapters = []
        self._current_index = 0
        self._font_size = 17
        self._font_family = "Noto Serif SC"
        self._font_color = RD_DARK
        self._bg_color = "#fcfaf7"
        self._line_spacing = 1.8
        self._auto_scroll_active = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.text_browser = QTextBrowser()
        self.text_browser.setOpenExternalLinks(False)
        self.text_browser.setReadOnly(True)
        self.text_browser.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.text_browser.verticalScrollBar().valueChanged.connect(self._on_scroll)
        layout.addWidget(self.text_browser)

        self._auto_timer = QTimer()
        self._auto_timer.timeout.connect(self._auto_scroll_step)
        self._auto_timer.setInterval(80)

        self.apply_style()

    def apply_style(self):
        is_light = self._bg_color.startswith("#") and int(self._bg_color[1:3], 16) > 128
        thumb = "#c4bdb2" if is_light else "#555"
        thumb_hover = "#a89f92" if is_light else "#777"
        self.text_browser.setStyleSheet(f"""
            QTextBrowser {{
                background-color: {self._bg_color};
                color: {self._font_color};
                font-family: "{self._font_family}";
                font-size: {self._font_size}px;
                padding: 20px 28px;
                line-height: {self._line_spacing};
                border: none;
            }}
            QScrollBar:vertical {{
                width: 10px; background: transparent; margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {thumb}; border-radius: 2px; min-height: 28px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {thumb_hover};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
        """)

    def set_content(self, text):
        html = self._format_html(text)
        self.text_browser.setHtml(html)
        cursor = QTextCursor(self.text_browser.document())
        cursor.select(QTextCursor.Document)
        block_format = QTextBlockFormat()
        block_format.setLineHeight(self._line_spacing * 100, QTextBlockFormat.ProportionalHeight)
        cursor.mergeBlockFormat(block_format)
        self.text_browser.verticalScrollBar().setValue(0)

    def _format_html(self, text):
        paragraphs = text.strip().split("\n")
        parts = []
        for index, p in enumerate(paragraphs):
            p = p.strip()
            if not p:
                parts.append("<div style='height:0.6em;'></div>")
                continue
            is_title = index == 0 and len(p) < 50
            p = escape(p)
            if is_title:
                parts.append(
                    f"<h2 style='text-align:center;font-size:{self._font_size+4}px;"
                    f"font-weight:600;color:{self._font_color};"
                    f"margin:1.6em 0 0.8em 0;'>{p}</h2>"
                )
            else:
                parts.append(
                    f"<p style='line-height:{self._line_spacing};"
                    f"margin:0.35em 0;font-size:{self._font_size}px;"
                    f"font-family:\"{self._font_family}\";"
                    f"color:{self._font_color};"
                    f"text-indent:2em;'>{p}</p>"
                )
        body = "\n".join(parts)
        return f"""
        <html><body style='background:{self._bg_color};padding:8px 20px;max-width:40em;margin:0 auto;'>
        {body}
        </body></html>
        """

    def set_chapters(self, chapters, index=0):
        self._chapters = chapters
        self._current_index = index
        self._load_current()

    def _load_current(self):
        if 0 <= self._current_index < len(self._chapters):
            content = self._chapters[self._current_index].get("content", "")
            title = self._chapters[self._current_index].get("title", "")
            self.set_content(f"{title}\n\n{content}")
            self.chapter_changed.emit(self._current_index, len(self._chapters))
        else:
            self.set_content(
                "栖岸 · 摸鱼小说阅读器\n\n\n"
                "Ctrl+O  打开本地小说\n"
                "Ctrl+F  搜索在线小说\n"
                "拖拽 TXT 文件到窗口\n\n"
                "← →  翻章  ·  Space  自动滚动\n"
                "Ctrl+`  隐藏到托盘"
            )

    def next_chapter(self):
        if self._current_index + 1 < len(self._chapters):
            self._current_index += 1
            self._load_current()
            if self._auto_scroll_active:
                self._auto_timer.start()

    def prev_chapter(self):
        if self._current_index > 0:
            self._current_index -= 1
            self._load_current()

    def go_to_chapter(self, index):
        if 0 <= index < len(self._chapters):
            self._current_index = index
            self._load_current()

    @property
    def current_chapter_index(self):
        return self._current_index

    def _on_scroll(self, value):
        # Manual scrolling must never skip the final paragraph.
        pass

    @contextmanager
    def defer_style(self):
        self._style_depth = getattr(self, "_style_depth", 0) + 1
        try:
            yield
        finally:
            self._style_depth -= 1
            if self._style_depth == 0 and getattr(self, "_style_pending", False):
                self._style_pending = False
                self._refresh_style()

    def _refresh_style(self):
        if getattr(self, "_style_depth", 0):
            self._style_pending = True
            return
        sb = self.text_browser.verticalScrollBar()
        ratio = sb.value() / max(1, sb.maximum())
        self.apply_style()
        self._load_current()
        sb.setValue(round(ratio * sb.maximum()))

    def toggle_auto_scroll(self):
        self._auto_scroll_active = not self._auto_scroll_active
        if self._auto_scroll_active:
            self._auto_timer.start()
        else:
            self._auto_timer.stop()

    def stop_auto_scroll(self):
        self._auto_scroll_active = False
        self._auto_timer.stop()

    def _auto_scroll_step(self):
        sb = self.text_browser.verticalScrollBar()
        if sb.value() >= sb.maximum():
            if self._current_index + 1 < len(self._chapters):
                self.next_chapter()
            else:
                self.stop_auto_scroll()
            return
        step = max(1, self._font_size // 4)
        sb.setValue(sb.value() + step)

    def set_font_size(self, size):
        self._font_size = max(10, min(48, size))
        self._refresh_style()

    def set_font_family(self, family):
        self._font_family = family
        self._refresh_style()

    def set_font_color(self, color):
        self._font_color = color
        self._refresh_style()

    def set_bg_color(self, color):
        self._bg_color = color
        self._refresh_style()

    def set_line_spacing(self, spacing):
        self._line_spacing = max(1.0, min(3.0, spacing))
        self._refresh_style()

    def set_stealth_mode(self, active):
        self.text_browser.setAttribute(
            Qt.WA_TransparentForMouseEvents, False
        )

        if active:
            self.text_browser.setFocus(Qt.OtherFocusReason)
