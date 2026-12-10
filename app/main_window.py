import os
from functools import wraps
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QApplication, QSplitter,
                             QFileDialog, QMessageBox, QMenu, QAction,
                             QSystemTrayIcon, QToolButton, QDialog, QLineEdit,
                             QListWidget, QListWidgetItem, QFrame, QSizePolicy,
                             QSlider, QComboBox, QToolTip, QInputDialog,
                             QScrollArea, QStackedWidget)
from PyQt5.QtCore import (Qt, QPoint, QRect, QTimer, QPropertyAnimation,
                           QEasingCurve, QEvent, pyqtSignal, QSize, QMimeData)
from PyQt5.QtGui import (QIcon, QPainter, QColor, QPen, QFont, QPixmap,
                          QCursor, QPalette, QMouseEvent, QKeyEvent,
                          QDragEnterEvent, QDropEvent)

from .reader_widget import ReaderWidget, ChapterList
from .book_manager import BookManager
from .source_manager import SourceManager
from .settings_dialog import SettingsDialog

# ── All themes ──────────────────────────────────────────────────
THEMES = {
    "default": {
        "name": "栖岸 · 森林",
        "bg": "#e8e4db",
        "surface": "#f5f2eb",
        "white": "#fcfaf7",
        "border": "#d9d4c9",
        "text": "#2b2825",
        "text_muted": "#7a7368",
        "text_light": "#b5aea3",
        "accent": "#4a7c59",
        "accent_hover": "#3d694a",
        "accent_light": "#e8f0e6",
        "danger": "#c14a3e",
        "reader_bg": "#fcfaf7",
        "reader_text": "#2b2825",
        "reader_font": "Noto Serif SC",
        "reader_size": 17,
        "radius": "8px",
        "translucent": False,
        "show_sidebar": True,
        "office_skin": False,
        "title_font_size": "12px",
        "title_letter_spacing": "3px",
        "title_weight": "500",
        "title_color_key": "accent",
    },
    "word": {
        "name": "Word 文档",
        "bg": "#f0f0f0",
        "surface": "#ffffff",
        "white": "#ffffff",
        "border": "#d4d4d4",
        "text": "#222222",
        "text_muted": "#888888",
        "text_light": "#aaaaaa",
        "accent": "#2b579a",
        "accent_hover": "#1d3f7a",
        "accent_light": "#e8eff7",
        "danger": "#d83a3a",
        "reader_bg": "#ffffff",
        "reader_text": "#222222",
        "reader_font": "Times New Roman",
        "reader_size": 12,
        "radius": "0px",
        "translucent": False,
        "show_sidebar": False,
        "office_skin": True,
        "title_font_size": "11px",
        "title_letter_spacing": "1px",
        "title_weight": "400",
        "title_color_key": "text_muted",
    },
    "notepad": {
        "name": "记事本",
        "bg": "#f0f0f0",
        "surface": "#ffffff",
        "white": "#ffffff",
        "border": "#d4d4d4",
        "text": "#000080",
        "text_muted": "#888888",
        "text_light": "#aaaaaa",
        "accent": "#000080",
        "accent_hover": "#000060",
        "accent_light": "#e8e8f0",
        "danger": "#d83a3a",
        "reader_bg": "#ffffff",
        "reader_text": "#000080",
        "reader_font": "Consolas",
        "reader_size": 12,
        "radius": "0px",
        "translucent": False,
        "show_sidebar": False,
        "office_skin": True,
        "title_font_size": "11px",
        "title_letter_spacing": "1px",
        "title_weight": "400",
        "title_color_key": "text_muted",
    },
    "code": {
        "name": "代码编辑器",
        "bg": "#1e1e1e",
        "surface": "#2d2d2d",
        "white": "#252526",
        "border": "#3a3a3a",
        "text": "#d4d4d4",
        "text_muted": "#999999",
        "text_light": "#777777",
        "accent": "#569cd6",
        "accent_hover": "#4a8bc2",
        "accent_light": "#2a3d52",
        "danger": "#f44336",
        "reader_bg": "#1e1e1e",
        "reader_text": "#d4d4d4",
        "reader_font": "Consolas",
        "reader_size": 14,
        "radius": "0px",
        "translucent": False,
        "show_sidebar": True,
        "office_skin": False,
        "title_font_size": "11px",
        "title_letter_spacing": "1px",
        "title_weight": "400",
        "title_color_key": "accent",
    },
    "transparent": {
        "name": "透明浮窗",
        "bg": "rgba(232, 228, 219, 0)",
        "surface": "rgba(245, 242, 235, 0)",
        "white": "rgba(252, 250, 247, 0)",
        "border": "rgba(217, 212, 201, 0)",
        "text": "#2b2825",
        "text_muted": "#7a7368",
        "text_light": "#b5aea3",
        "accent": "#4a7c59",
        "accent_hover": "#3d694a",
        "accent_light": "rgba(232, 240, 230, 120)",
        "danger": "#c14a3e",
        "reader_bg": "rgba(252, 250, 247, 0)",
        "reader_text": "#2b2825",
        "reader_font": "Noto Serif SC",
        "reader_size": 17,
        "radius": "8px",
        "translucent": True,
        "show_sidebar": True,
        "office_skin": False,
        "title_font_size": "12px",
        "title_letter_spacing": "3px",
        "title_weight": "500",
        "title_color_key": "accent",
    },
}


class SideRail(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(40)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        spacer = QWidget()
        spacer.setFixedHeight(28)
        layout.addWidget(spacer)

        self.btn_toggle = QToolButton()
        self.btn_toggle.setText("≡")
        self.btn_toggle.setToolTip("菜单 (右键也🉑)")

        self.btn_prev = QToolButton()
        self.btn_prev.setText("◂")
        self.btn_prev.setToolTip("上一章 (←)")

        self.btn_next = QToolButton()
        self.btn_next.setText("▸")
        self.btn_next.setToolTip("下一章 (→)")

        self.btn_toc = QToolButton()
        self.btn_toc.setText("☰")
        self.btn_toc.setToolTip("目录 (T)")
        self.btn_toc.setCheckable(True)

        self.btn_font = QToolButton()
        self.btn_font.setText("T")
        self.btn_font.setToolTip("字号 (Ctrl+↑↓)")

        self.btn_stealth = QToolButton()
        self.btn_stealth.setText("⊙")
        self.btn_stealth.setToolTip("隐身模式")
        self.btn_stealth.setCheckable(True)

        self.btn_min = QToolButton()
        self.btn_min.setText("−")
        self.btn_min.setToolTip("到托盘")

        self.btn_close = QToolButton()
        self.btn_close.setText("×")
        self.btn_close.setToolTip("关闭")

        self._normal_btns = [self.btn_toggle, self.btn_prev, self.btn_next,
                             self.btn_toc, self.btn_font, self.btn_stealth,
                             self.btn_min]

        for btn in self._normal_btns + [self.btn_close]:
            layout.addWidget(btn)
        layout.addStretch()

    def apply_colors(self, t):
        self.setStyleSheet(f"background: {t['surface']}; border-right: 1px solid {t['border']};")
        for btn in self._normal_btns:
            btn.setStyleSheet(f"""
                QToolButton {{ color: {t['text_muted']}; border: none; padding: 6px 0;
                    font-size: 15px; border-radius: 4px; }}
                QToolButton:hover {{ color: {t['accent']}; background: {t['accent_light']}; }}
                QToolButton:checked {{ color: {t['accent']}; }}
            """)
        self.btn_close.setStyleSheet(f"""
            QToolButton {{ color: {t['text_muted']}; border: none; padding: 6px 0;
                font-size: 15px; border-radius: 4px; }}
            QToolButton:hover {{ color: white; background: {t['danger']}; }}
        """)


class ReaderPage(QWidget):
    page_clicked_left = pyqtSignal()
    page_clicked_right = pyqtSignal()

    def __init__(self, reader, parent=None):
        super().__init__(parent)
        self._reader = reader
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(reader)

    def mouseReleaseEvent(self, event):
        w = self.width()
        x = event.pos().x()
        if event.button() == Qt.LeftButton:
            if x < w * 0.35:
                self.page_clicked_left.emit()
            else:
                self.page_clicked_right.emit()
        super().mouseReleaseEvent(event)


def batch_reader_style(method):
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        with self.reader.defer_style():
            return method(self, *args, **kwargs)
    return wrapped


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._stealth = False
        self._dragging = False
        self._drag_pos = QPoint()
        self._resizing = False
        self._resize_edge = None
        self._resize_start_pos = None
        self._resize_start_rect = None
        self._toc_visible = False

        self.book_manager = BookManager()
        self.source_manager = SourceManager()
        self._config = self.book_manager.load_config()

        self._setup_window()
        self._setup_ui()
        self._setup_tray()
        self._setup_shortcuts()

        self._auto_save_timer = QTimer()
        self._auto_save_timer.timeout.connect(self._auto_save)
        self._auto_save_timer.start(30000)

        self._apply_config()
        self._restore_last_book()

    def _setup_window(self):
        self.setWindowTitle("栖岸")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowSystemMenuHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)

        size = self._config.get("window_size", (820, 640))
        self.resize(*size)
        pos = self._config.get("window_pos", None)
        if pos:
            self.move(pos[0], pos[1])

    def _setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        self._root_layout = QVBoxLayout(root)
        self._root_layout.setContentsMargins(0, 0, 0, 0)
        self._root_layout.setSpacing(0)

        # title bar
        title = QWidget()
        title.setFixedHeight(32)
        tl = QHBoxLayout(title)
        tl.setContentsMargins(14, 0, 8, 0)

        self.title_label = QLabel("栖岸")
        self.title_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        tl.addWidget(self.title_label)
        tl.addStretch()

        self.title_stealth_btn = QToolButton()
        self.title_stealth_btn.setText("⊙")
        self.title_stealth_btn.setToolTip("隐身")
        self.title_stealth_btn.clicked.connect(self.toggle_stealth)

        self.title_min_btn = QToolButton()
        self.title_min_btn.setText("−")
        self.title_min_btn.setToolTip("最小化")
        self.title_min_btn.clicked.connect(self.hide_to_tray)

        self.title_close_btn = QToolButton()
        self.title_close_btn.setText("×")
        self.title_close_btn.setToolTip("关闭")
        self.title_close_btn.clicked.connect(self.close_app)

        for btn in [self.title_stealth_btn, self.title_min_btn]:
            tl.addWidget(btn)
        tl.addWidget(self.title_close_btn)
        self._title_bar = title

        # body
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # sidebar
        self.sidebar = SideRail()
        self.sidebar.btn_toggle.clicked.connect(self._show_menu)
        self.sidebar.btn_prev.clicked.connect(self._prev_chapter)
        self.sidebar.btn_next.clicked.connect(self._next_chapter)
        self.sidebar.btn_toc.clicked.connect(self._toggle_toc)
        self.sidebar.btn_font.clicked.connect(self._cycle_font)
        self.sidebar.btn_stealth.clicked.connect(self.toggle_stealth)
        self.sidebar.btn_min.clicked.connect(self.hide_to_tray)
        self.sidebar.btn_close.clicked.connect(self.close_app)
        body_layout.addWidget(self.sidebar)

        # content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.chapter_list = ChapterList()
        self.chapter_list.chapter_selected.connect(self._go_to_chapter)
        content_layout.addWidget(self.chapter_list)
        self.chapter_list.setVisible(False)

        self.reader = ReaderWidget()
        self.reader.chapter_changed.connect(self._on_chapter)
        self.reader.setContextMenuPolicy(Qt.CustomContextMenu)
        self.reader.customContextMenuRequested.connect(self._show_menu)

        page = ReaderPage(self.reader)
        page.page_clicked_left.connect(self._prev_chapter)
        page.page_clicked_right.connect(self._next_chapter)
        content_layout.addWidget(page, 1)

        # bottom strip
        self._strip = QWidget()
        self._strip.setFixedHeight(30)
        sl = QHBoxLayout(self._strip)
        sl.setContentsMargins(12, 0, 12, 0)
        sl.setSpacing(6)

        self.progress_label = QLabel("—")
        sl.addWidget(self.progress_label)
        sl.addStretch()
        self.status_label = QLabel("就绪")
        sl.addWidget(self.status_label)
        content_layout.addWidget(self._strip)

        body_layout.addWidget(content, 1)
        self._root_layout.addWidget(title)
        self._root_layout.addWidget(body, 1)
        self._build_control_panel()

        self._root = root
        self._body = body

        if self._config.get("stealth_mode", False):
            self._stealth = True
            self._apply_stealth()

    def _build_control_panel(self):
        self.control_panel = QWidget()
        layout = QVBoxLayout(self.control_panel)
        layout.setContentsMargins(10, 6, 10, 6)
        settings = QHBoxLayout()
        settings.addWidget(QLabel("字号"))
        self.font_size_combo = QComboBox()
        self.font_size_combo.addItems([str(n) for n in range(10, 49)])
        self.font_size_combo.setCurrentText(str(self._config.get("font_size", 17)))
        self.font_size_combo.currentTextChanged.connect(self._set_toolbar_font)
        settings.addWidget(self.font_size_combo)
        settings.addWidget(QLabel("透明度"))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(20, 100)
        self.opacity_slider.setValue(round(self._config.get("window_opacity", 1.0) * 100))
        self.opacity_slider.setMinimumWidth(70)
        self.opacity_slider.valueChanged.connect(self._on_opacity_change)
        settings.addWidget(self.opacity_slider, 1)
        self.btn_always_top = QToolButton()
        self.btn_always_top.setText("置顶")
        self.btn_always_top.setCheckable(True)
        self.btn_always_top.setChecked(self._config.get("always_on_top", False))
        self.btn_always_top.toggled.connect(self._toggle_always_top)
        settings.addWidget(self.btn_always_top)
        layout.addLayout(settings)
        actions = QHBoxLayout()
        for label, callback in [("打开", self.open_local_file), ("搜索", self.show_search_dialog),
                                ("目录", self._toggle_toc), ("上一章", self._prev_chapter),
                                ("下一章", self._next_chapter), ("主题", self._show_menu),
                                ("设置", self.show_settings)]:
            button = QToolButton()
            button.setText(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        actions.addStretch()
        layout.addLayout(actions)
        self._root_layout.addWidget(self.control_panel)

    def _set_toolbar_font(self, text):
        self._config["font_size"] = int(text)
        self.reader.set_font_size(int(text))

    def _on_opacity_change(self, value):
        self._config["window_opacity"] = value / 100
        self.setWindowOpacity(value / 100)

    def _toggle_always_top(self, active):
        self._config["always_on_top"] = active
        visible = self.isVisible()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, active)
        if visible:
            self.show()

    def _tb_style(self, t, btn):
        is_close = btn is self.title_close_btn
        return f"""
            QToolButton {{ color: {t['text_muted']}; border: none;
                padding: 2px 10px; font-size: 13px; border-radius: 4px; }}
            QToolButton:hover {{ color: {'white' if is_close else t['accent']};
                background: {t['danger'] if is_close else t['accent_light']}; }}
        """

    @batch_reader_style
    def _apply_theme(self, key):
        t = THEMES.get(key, THEMES["default"])
        self._config["theme"] = key

        self.setAttribute(Qt.WA_TranslucentBackground, t["translucent"])

        tc = t[t["title_color_key"]]
        self._root.setStyleSheet(f"background: {t['bg']}; border-radius: {t['radius']};")
        self._title_bar.setStyleSheet(
            f"background: {t['surface']}; border-top-left-radius: {t['radius']};"
            f"border-top-right-radius: {t['radius']};"
        )
        self.title_label.setStyleSheet(
            f"color: {tc}; font-size: {t['title_font_size']};"
            f"font-weight: {t['title_weight']}; letter-spacing: {t['title_letter_spacing']};"
        )
        self._body.setStyleSheet(f"background: {t['white']};")
        self._strip.setStyleSheet(f"background: {t['surface']}; border-top: 1px solid {t['border']};")
        self.progress_label.setStyleSheet(f"color: {t['text_light']}; font-size: 11px;")
        self.status_label.setStyleSheet(f"color: {t['text_light']}; font-size: 11px;")

        for btn in [self.title_stealth_btn, self.title_min_btn, self.title_close_btn]:
            btn.setStyleSheet(self._tb_style(t, btn))

        self.sidebar.apply_colors(t)
        self.reader.set_bg_color(t["reader_bg"])
        self.reader.set_font_color(t["reader_text"])
        self.reader.set_font_family(t["reader_font"])

        sidebar_visible = t["show_sidebar"] and not self._stealth
        title_visible = t.get("show_titlebar", True) and not self._stealth
        self.sidebar.setVisible(sidebar_visible)
        self._title_bar.setVisible(title_visible)
        self.control_panel.setVisible(not self._stealth)
        self.control_panel.setStyleSheet(
            f"QWidget {{ background: {t['surface']}; color: {t['text']}; }}"
            f"QToolButton {{ padding: 5px; border: 1px solid {t['border']}; border-radius: 4px; }}"
            f"QToolButton:hover, QToolButton:checked {{ background: {t['accent_light']}; }}"
        )

    def _setup_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray_icon = QSystemTrayIcon(self)
        pix = QPixmap(32, 32)
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor(THEMES["default"]["accent"]))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(2, 2, 28, 28, 6, 6)
        p.setPen(QColor(THEMES["default"]["white"]))
        p.setFont(QFont("Segoe UI", 14, QFont.Bold))
        p.drawText(pix.rect(), Qt.AlignCenter, "栖")
        p.end()
        self.tray_icon.setIcon(QIcon(pix))
        self.tray_icon.setToolTip("栖岸 · 摸鱼阅读")

        m = QMenu()
        m.addAction("显示/隐藏", self.toggle_visible)
        m.addSeparator()
        m.addAction("退出", self.close_app)
        self.tray_icon.setContextMenu(m)
        self.tray_icon.activated.connect(
            lambda r: self.toggle_visible() if r == QSystemTrayIcon.DoubleClick else None
        )
        self.tray_icon.show()

    def _setup_shortcuts(self):
        from PyQt5.QtWidgets import QShortcut
        from PyQt5.QtGui import QKeySequence
        for ks, fn in [
            ("Ctrl+`", self.hide_to_tray),
            ("Ctrl+Q", self.close_app),
            ("Ctrl+Shift+S", self.toggle_stealth),
            ("Ctrl+S", self.show_settings),
            ("Ctrl+O", self.open_local_file),
            ("Ctrl+F", self.show_search_dialog),
            ("Right", self._next_chapter),
            ("Left", self._prev_chapter),
            ("Ctrl+Up", lambda: self._change_font(2)),
            ("Ctrl+Down", lambda: self._change_font(-2)),
            ("Space", self._toggle_auto_scroll),
            ("T", self._toggle_toc),
            ("Escape", self.toggle_stealth),
        ]:
            s = QShortcut(QKeySequence(ks), self)
            s.activated.connect(fn)

    # ── Actions ──

    def toggle_stealth(self):
        self._stealth = not self._stealth
        self._apply_stealth()
        self.sidebar.btn_stealth.setChecked(self._stealth)

    def _apply_stealth(self):
        t = THEMES.get(self._config.get("theme", "default"), THEMES["default"])
        sb_vis = t["show_sidebar"] and not self._stealth
        tb_vis = t.get("show_titlebar", True) and not self._stealth
        self.sidebar.setVisible(sb_vis)
        self._title_bar.setVisible(tb_vis)
        self.control_panel.setVisible(not self._stealth)
        self.chapter_list.setVisible(self._toc_visible and not self._stealth)
        self.sidebar.btn_stealth.setChecked(self._stealth)
        self.reader.set_stealth_mode(self._stealth)

    def toggle_visible(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()

    def hide_to_tray(self):
        if hasattr(self, 'tray_icon') and self.tray_icon.isVisible():
            self.hide()
        else:
            self.showMinimized()

    def close_app(self):
        self.book_manager.save_progress()
        self._save_config()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.hide()
        QApplication.quit()

    def show_settings(self):
        dlg = SettingsDialog(self._config, self)
        if dlg.exec_() == QDialog.Accepted:
            self._config.update(dlg.get_config())
            self._apply_config()
            self._save_config()

    def open_local_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "打开小说", "", "文本文件 (*.txt);;所有文件 (*.*)"
        )
        if path:
            try:
                book = self.book_manager.load_local_book(path)
                self.reader.set_chapters(book.chapters, book.current_chapter_index)
                self._update_title()
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法打开:\n{e}")

    def show_search_dialog(self):
        if not self.source_manager.sources:
            QMessageBox.information(self, "提示", "暂无在线书源\n请将书源 .py 放到 sources/ 目录")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("在线搜索")
        dialog.setFixedSize(480, 400)
        t = THEMES.get(self._config.get("theme", "default"), THEMES["default"])
        dialog.setStyleSheet(f"""
            QDialog {{ background: {t['surface']}; color: {t['text']}; }}
            QLineEdit {{ background: {t['white']}; color: {t['text']};
                border: 1px solid {t['border']}; border-radius: 6px; padding: 6px 12px;
                font-size: 13px; }}
            QPushButton {{ background: {t['accent']}; color: white; border: none;
                border-radius: 6px; padding: 6px 20px; }}
            QPushButton:hover {{ background: {t['accent_hover']}; }}
            QListWidget {{ background: {t['white']}; color: {t['text']};
                border: 1px solid {t['border']}; border-radius: 6px; }}
            QListWidget::item {{ padding: 8px 12px; }}
            QListWidget::item:hover {{ background: {t['accent_light']}; }}
            QLabel {{ color: {t['text_muted']}; }}
        """)
        lo = QVBoxLayout(dialog)

        sr = QHBoxLayout()
        inp = QLineEdit()
        inp.setPlaceholderText("书名或作者...")
        btn = QPushButton("搜索")
        sr.addWidget(inp)
        sr.addWidget(btn)
        lo.addLayout(sr)

        lst = QListWidget()
        lo.addWidget(lst)
        st = QLabel("")
        lo.addWidget(st)

        def do_search():
            kw = inp.text().strip()
            if not kw:
                return
            st.setText("搜索中...")
            lst.clear()
            QApplication.processEvents()
            try:
                rs = self.source_manager.search_all(kw)
                if not rs:
                    st.setText("无结果")
                    return
                for r in rs:
                    item = QListWidgetItem(f"{r.get('title','?')} — {r.get('author','?')}  [{r.get('source','?')}]")
                    item.setData(Qt.UserRole, r)
                    lst.addItem(item)
                st.setText(f"找到 {len(rs)} 个")
            except Exception as e:
                st.setText(f"出错: {e}")

        btn.clicked.connect(do_search)
        inp.returnPressed.connect(do_search)

        def pick(item):
            data = item.data(Qt.UserRole)
            if not data:
                return
            so = data.get("source_obj")
            url = data.get("url", "")
            if not so or not url:
                return
            chs = self.source_manager.get_chapters(so, url)
            if not chs:
                QMessageBox.warning(dialog, "错误", "获取章节失败")
                return
            from .book_manager import Book
            bk = Book(title=data.get("title","?"), author=data.get("author","?"))
            bk.chapters = chs
            bk.total_chapters = len(chs)
            bk.source = data.get("source","")
            bk.book_url = url
            self.book_manager.current_book = bk
            self.reader.set_chapters(bk.chapters, 0)
            self._update_title()
            dialog.accept()

        lst.itemDoubleClicked.connect(pick)
        dialog.exec_()

    def _prev_chapter(self):
        self.reader.prev_chapter()
        self._update_progress()

    def _next_chapter(self):
        self.reader.next_chapter()
        self._update_progress()

    def _go_to_chapter(self, idx):
        self.reader.go_to_chapter(idx)
        self._update_progress()

    def _toggle_toc(self):
        self._toc_visible = not self._toc_visible
        self.chapter_list.setVisible(self._toc_visible and not self._stealth)
        self.sidebar.btn_toc.setChecked(self._toc_visible)
        if self._toc_visible and self.book_manager.current_book:
            self.chapter_list.set_chapters(self.book_manager.current_book.chapters)
            self.chapter_list.highlight(self.reader.current_chapter_index)

    def _toggle_auto_scroll(self):
        self.reader.toggle_auto_scroll()

    def _change_font(self, delta):
        sz = self._config.get("font_size", 17) + delta
        sz = max(10, min(48, sz))
        self._config["font_size"] = sz
        self.reader.set_font_size(sz)
        self.font_size_combo.setCurrentText(str(sz))

    def _cycle_font(self):
        self.show_settings()

    def _on_chapter(self, idx, total):
        if self.book_manager.current_book:
            self.book_manager.current_book.current_chapter_index = idx
        self._update_progress()
        if self._toc_visible:
            self.chapter_list.highlight(idx)

    def _update_progress(self):
        b = self.book_manager.current_book
        if b and b.chapters:
            cur = self.reader.current_chapter_index + 1
            total = len(b.chapters)
            self.progress_label.setText(f"{cur}/{total}")
            pct = int(cur / total * 100)
            self.status_label.setText(f"{pct}%")
        else:
            self.progress_label.setText("—")
            self.status_label.setText("就绪")

    def _update_title(self):
        if self.book_manager.current_book:
            self.chapter_list.set_chapters(self.book_manager.current_book.chapters)
            self.chapter_list.highlight(self.reader.current_chapter_index)
        b = self.book_manager.current_book
        if b:
            self.title_label.setText(b.title + (f" · {b.author}" if b.author else ""))

    def _show_menu(self):
        t = THEMES.get(self._config.get("theme", "default"), THEMES["default"])
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background: {t['white']}; color: {t['text']};
                border: 1px solid {t['border']}; border-radius: 8px; padding: 4px; }}
            QMenu::item {{ padding: 8px 28px; border-radius: 5px; margin: 2px 4px; }}
            QMenu::item:selected {{ background: {t['accent_light']}; color: {t['accent_hover']}; }}
            QMenu::separator {{ height: 1px; background: {t['border']}; margin: 4px 16px; }}
        """)
        menu.addAction("📂 打开本地小说", self.open_local_file)
        menu.addAction("🔍 搜索在线小说", self.show_search_dialog)
        menu.addSeparator()
        sm = menu.addMenu("🎨 界面主题")
        for k, v in THEMES.items():
            a = sm.addAction(v["name"])
            a.setData(k)
        sm.triggered.connect(lambda a: self._apply_theme(a.data()))
        menu.addAction("⚙ 设置", self.show_settings)
        menu.addSeparator()
        if self._stealth:
            menu.addAction("⊙ 退出隐身", self.toggle_stealth)
        menu.addAction("− 隐藏到托盘", self.hide_to_tray)
        menu.addAction("× 关闭", self.close_app)
        menu.exec_(QCursor.pos())

    @batch_reader_style
    def _apply_config(self):
        cfg = self._config
        theme_key = cfg.get("theme", "default")
        if theme_key not in THEMES:
            theme_key = "default"
        self._apply_theme(theme_key)
        self.reader.set_font_family(cfg.get("font_family", THEMES["default"]["reader_font"]))
        self.reader.set_font_size(cfg.get("font_size", THEMES["default"]["reader_size"]))
        self.reader.set_font_color(cfg.get("font_color", THEMES["default"]["reader_text"]))
        self.reader.set_bg_color(cfg.get("bg_color", THEMES["default"]["reader_bg"]))
        self.reader.set_line_spacing(cfg.get("line_spacing", 1.8))
        self.setWindowOpacity(cfg.get("window_opacity", 1.0))
        self.font_size_combo.blockSignals(True)
        self.font_size_combo.setCurrentText(str(cfg.get("font_size", 17)))
        self.font_size_combo.blockSignals(False)
        self.opacity_slider.blockSignals(True)
        self.opacity_slider.setValue(round(cfg.get("window_opacity", 1.0) * 100))
        self.opacity_slider.blockSignals(False)
        self.btn_always_top.setChecked(cfg.get("always_on_top", False))
        self._toggle_always_top(cfg.get("always_on_top", False))

    def _save_config(self):
        self._config["window_size"] = (self.width(), self.height())
        self._config["window_pos"] = (self.x(), self.y())
        self.book_manager.save_config(self._config)

    def _auto_save(self):
        self.book_manager.save_progress()
        self._save_config()

    def _restore_last_book(self):
        if self.book_manager.recent_books:
            last = self.book_manager.recent_books[0]
            if last.file_path and os.path.exists(last.file_path):
                try:
                    bk = self.book_manager.load_local_book(last.file_path)
                    self.reader.set_chapters(bk.chapters, bk.current_chapter_index)
                    self._update_title()
                    self._update_progress()
                except Exception:
                    pass

    # ── Window Management ──

    def _can_drag(self, pos):
        return not self._stealth and pos.y() <= 32

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.pos()
            edge = self._get_edge(pos)
            if edge:
                self._resizing = True
                self._resize_edge = edge
                self._resize_start_pos = event.globalPos()
                self._resize_start_rect = self.geometry()
            elif self._can_drag(pos):
                self._dragging = True
                self._drag_pos = event.globalPos() - self.geometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._resizing and self._resize_edge and self._resize_start_rect:
            d = event.globalPos() - self._resize_start_pos
            r = QRect(self._resize_start_rect)
            e = self._resize_edge
            if "l" in e:
                r.setLeft(r.left() + d.x())
            if "r" in e:
                r.setRight(r.right() + d.x())
            if "t" in e:
                r.setTop(r.top() + d.y())
            if "b" in e:
                r.setBottom(r.bottom() + d.y())
            if r.width() >= 300 and r.height() >= 200:
                self.setGeometry(r)
        elif self._dragging:
            self.move(event.globalPos() - self._drag_pos)
        else:
            e = self._get_edge(event.pos())
            if e:
                if e in ("l","r"):
                    self.setCursor(Qt.SizeHorCursor)
                elif e in ("t","b"):
                    self.setCursor(Qt.SizeVerCursor)
                elif e in ("tl","br"):
                    self.setCursor(Qt.SizeFDiagCursor)
                elif e in ("tr","bl"):
                    self.setCursor(Qt.SizeBDiagCursor)
            else:
                self.setCursor(Qt.ArrowCursor)

    def mouseReleaseEvent(self, event):
        self._resizing = False
        self._resize_edge = None
        self._resize_start_pos = None
        self._resize_start_rect = None
        self._dragging = False
        self.setCursor(Qt.ArrowCursor)

    def _get_edge(self, pos):
        m = 4
        r = self.rect()
        e = ""
        if pos.x() <= m:
            e += "l"
        if pos.x() >= r.width() - m:
            e += "r"
        if pos.y() <= m:
            e += "t"
        if pos.y() >= r.height() - m:
            e += "b"
        return e if e else ""

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.toLocalFile().endswith('.txt'):
                    event.acceptProposedAction()
                    return

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.endswith('.txt'):
                try:
                    bk = self.book_manager.load_local_book(path)
                    self.reader.set_chapters(bk.chapters, bk.current_chapter_index)
                    self._update_title()
                    self._update_progress()
                except Exception as e:
                    QMessageBox.warning(self, "错误", f"无法打开:\n{e}")
                break

    def resizeEvent(self, event):
        super().resizeEvent(event)

    def closeEvent(self, event):
        self.book_manager.save_progress()
        self._save_config()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.hide()
        event.accept()
